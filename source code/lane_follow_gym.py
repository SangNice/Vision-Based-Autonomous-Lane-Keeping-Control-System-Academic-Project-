import csv
import time
from pathlib import Path
import cv2
import gymnasium as gym
import gym_donkeycar  # noqa: F401
import numpy as np

# CẤU HÌNH CHÍNH
ENV_NAME = "donkey-generated-roads-v0"
AUTO_LAUNCH_SIM = True
SIM_PATH = r"G:\DonkeySimWin\donkey_sim.exe"
PORT = 9091
SAVE_CSV = True
CSV_PATH = Path("run_log.csv")
SHOW_DEBUG = True


# THÔNG SỐ VISION + CONTROL

ROI_NEAR_TOP = 75
ROI_NEAR_HEIGHT = 35
ROI_FAR_TOP = 60
ROI_FAR_HEIGHT = 15

# Vạch vàng bên trái
YELLOW_LOW = np.array([14, 100, 122], dtype=np.uint8)
YELLOW_HIGH = np.array([30, 200, 255], dtype=np.uint8)
# Vạch trắng bên phải
WHITE_LOW = np.array([0, 0, 180], dtype=np.uint8)
WHITE_HIGH = np.array([180, 45, 255], dtype=np.uint8)

# THÔNG SỐ CĂN LÀN

TARGET_X = 80             

LANE_OFFSET = 45 # Khoảng cách từ tâm lý tưởng đến vạch trắng     

# BỘ ĐIỀU KHIỂN PID
KP_NEAR = 0.004
KP_FAR = 0.003
KD = 0.035

BASE_THROTTLE = 0.15
MIN_THROTTLE = 0.05
MAX_STEER = 0.8
MIN_HIST_PEAK = 5

class LaneFollowerGym:
    def __init__(self):
        self.prev_error = 0.0
        self.step_count = 0
        self.smoothed_steering = 0.0 # Bộ lọc chống rung lắc vô lăng
        self.csv_file = None
        self.csv_writer = None

    def setup_csv(self):
        if not SAVE_CSV: return
        self.csv_file = open(CSV_PATH, "w", newline="", encoding="utf-8")
        self.csv_writer = csv.writer(self.csv_file)
        self.csv_writer.writerow(["step","reward","steering","throttle","error"])

    def get_dual_mask(self, roi_rgb):
        hsv = cv2.cvtColor(roi_rgb, cv2.COLOR_RGB2HSV)
        hsv = cv2.GaussianBlur(hsv, (5, 5), 0)
        mask_y = cv2.inRange(hsv, YELLOW_LOW, YELLOW_HIGH)
        mask_w = cv2.inRange(hsv, WHITE_LOW, WHITE_HIGH)
        return mask_y, mask_w

    def get_line_pos(self, mask):
        hist = np.sum(mask > 0, axis=0)
        if hist.max() > MIN_HIST_PEAK:
            indices = np.arange(len(hist))
            return int(np.average(indices, weights=hist))
        return None

    def find_center_from_masks(self, mask_y, mask_w):
        lx = self.get_line_pos(mask_y)
        rx = self.get_line_pos(mask_w)
        if lx is not None and rx is not None:
            return (lx + rx) / 2, lx, rx
        elif rx is not None:
            return rx - LANE_OFFSET, None, rx 
        elif lx is not None:
            return lx + LANE_OFFSET, lx, None
        return None, None, None

    def compute_control(self, obs_rgb):
        h, w, _ = obs_rgb.shape
        debug = obs_rgb.copy()

        # THÊM VÀO: TRÍCH XUẤT MẶT NẠ LỌC MÀU TOÀN KHUNG HÌNH
        # ====================================================
        hsv_full = cv2.cvtColor(obs_rgb, cv2.COLOR_RGB2HSV)
        mask_y_full = cv2.inRange(hsv_full, YELLOW_LOW, YELLOW_HIGH)
        mask_w_full = cv2.inRange(hsv_full, WHITE_LOW, WHITE_HIGH)
        
        # Tạo một canvas nền đen có cùng kích thước
        mask_visual = np.zeros_like(obs_rgb)
        mask_visual[mask_y_full > 0] = [255, 255, 0]   # Điểm màu vàng -> Tô màu Vàng
        mask_visual[mask_w_full > 0] = [255, 255, 255] # Điểm màu trắng -> Tô màu Trắng
        
        # Vẽ các khung chữ nhật để xem Camera đang quét vạch ở vùng nào
        # Vùng ROI Gần (Near): Khung màu Đỏ
        cv2.rectangle(mask_visual, (0, ROI_NEAR_TOP), (w, ROI_NEAR_TOP + ROI_NEAR_HEIGHT), (255, 0, 0), 1)
        # Vùng ROI Xa (Far): Khung màu Xanh Dương
        cv2.rectangle(mask_visual, (0, ROI_FAR_TOP), (w, ROI_FAR_TOP + ROI_FAR_HEIGHT), (0, 0, 255), 1)
        
        # Lưu vào thuộc tính của class để hàm main hiển thị
        self.mask_visual = mask_visual
        # ====================================================

        roi_n = obs_rgb[ROI_NEAR_TOP:ROI_NEAR_TOP+ROI_NEAR_HEIGHT, :, :]
        my_n, mw_n = self.get_dual_mask(roi_n)
        center_n, lx_n, rx_n = self.find_center_from_masks(my_n, mw_n)

        roi_f = obs_rgb[ROI_FAR_TOP:ROI_FAR_TOP+ROI_FAR_HEIGHT, :, :]
        my_f, mw_f = self.get_dual_mask(roi_f)
        center_f, lx_f, rx_f = self.find_center_from_masks(my_f, mw_f)

        if center_n is None:
            self.smoothed_steering *= 0.9
            return self.smoothed_steering, MIN_THROTTLE, None, TARGET_X, self.prev_error, debug

        if center_f is None: 
            center_f = center_n

        # sai số bám
        err_near = center_n - TARGET_X 
        err_far = center_f - TARGET_X
        # độ thay đổi sai số
        d_err = err_near - self.prev_error
        self.prev_error = err_near

        # Tính toán góc lái
        raw_steering = (KP_NEAR * err_near) + (KP_FAR * err_far) + (KD * d_err)
        raw_steering = float(np.clip(raw_steering, -MAX_STEER, MAX_STEER))
        
        # Làm mượt vô lăng (Chống rung lắc)
        self.smoothed_steering = (0.6 * self.smoothed_steering) + (0.4 * raw_steering)
        
        throttle = float(np.clip(BASE_THROTTLE - abs(self.smoothed_steering)*0.1, MIN_THROTTLE, 0.25))

        # --- VẼ DEBUG (Đã chuẩn hóa màu RGB) ---
        # THÊM MỚI: Vẽ khung ROI Gần (Màu Đỏ) và ROI Xa (Màu Xanh Dương) lên cửa sổ debug
        cv2.rectangle(debug, (0, ROI_NEAR_TOP), (w, ROI_NEAR_TOP + ROI_NEAR_HEIGHT), (255, 0, 0), 1)
        cv2.rectangle(debug, (0, ROI_FAR_TOP), (w, ROI_FAR_TOP + ROI_FAR_HEIGHT), (0, 0, 255), 1)
        for y, lx, rx, cx in [(ROI_NEAR_TOP, lx_n, rx_n, center_n), (ROI_FAR_TOP, lx_f, rx_f, center_f)]:
            if lx: cv2.circle(debug, (int(lx), y + int(ROI_NEAR_HEIGHT/2)), 4, (0, 255, 0), -1)

            if rx: cv2.circle(debug, (int(rx), y + int(ROI_NEAR_HEIGHT/2)), 4, (0, 0, 255), -1)
            
            if cx: cv2.circle(debug, (int(cx), y + 5), 3, (255, 0, 0), -1)

        cv2.line(debug, (TARGET_X, 0), (TARGET_X, h), (0, 255, 255), 1)
        # Chèn chữ in thông số lên màn hình debug
        cv2.putText(debug, f"Steer: {self.smoothed_steering:.3f}", (5, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(debug, f"Error: {err_near:.1f}", (5, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(debug, f"Throttle: {throttle:.3f}", (5, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
       
        return self.smoothed_steering, throttle, center_n, TARGET_X, err_near, debug

    def log_step(self, reward, terminated, truncated, steering, throttle, lane_x, target_x, error, info):
        if not self.csv_writer: return
        pos = info.get("pos", (None, None, None))
        self.csv_writer.writerow([
            self.step_count, reward, terminated, truncated, steering, throttle,
            lane_x, target_x, error, info.get("cte"), info.get("speed"),
            info.get("hit"), info.get("last_lap_time"), pos[0], pos[1], pos[2],
        ])

    def close_csv(self):
        if self.csv_file: self.csv_file.close()

    def reset_state(self):
        self.prev_error = 0.0
        self.step_count = 0
        self.smoothed_steering = 0.0

def make_env():
    if AUTO_LAUNCH_SIM:
        conf = {"exe_path": SIM_PATH, "port": PORT}
        return gym.make(ENV_NAME, conf=conf)
    return gym.make(ENV_NAME)

def main():
    controller = LaneFollowerGym()
    controller.setup_csv()
    env = make_env()

    try:
        obs, info = env.reset()
        controller.reset_state()
        time.sleep(1.0)

        # Đẩy xe qua vạch xuất phát
        for _ in range(12):
            action = np.array([0.0, 0.16], dtype=np.float32)
            obs, reward, terminated, truncated, info = env.step(action)
            if terminated or truncated:
                obs, info = env.reset()
                time.sleep(0.5)
        
        while True:
            steering, throttle, lane_x, target_x, error, debug = controller.compute_control(obs)

            action = np.array([steering, throttle], dtype=np.float32)
            obs, reward, terminated, truncated, info = env.step(action)

            controller.step_count += 1
            controller.log_step(
                reward, terminated, truncated, steering, throttle, 
                lane_x, target_x, error, info
            )

            if controller.step_count % 5 == 0: 
                print(f"step={controller.step_count} steer={steering:.3f}" 
                      f"throttle={throttle:.3f} err={error:.2f}")

            if SHOW_DEBUG:
                debug_resized = cv2.resize(debug, (320, 240))
                # Chuyển đổi lại BGR để cv2.imshow hiển thị đúng màu
                cv2.imshow("donkey_debug", cv2.cvtColor(debug_resized, cv2.COLOR_RGB2BGR))
                
                # THÊM VÀO: HIỂN THỊ CỬA SỔ PHÂN TÍCH ẢNH CAMERA
                if hasattr(controller, 'mask_visual') and controller.mask_visual is not None:
                    mask_resized = cv2.resize(controller.mask_visual, (320, 240))
                    cv2.imshow("donkey_mask_view", cv2.cvtColor(mask_resized, cv2.COLOR_RGB2BGR))
                
                key = cv2.waitKey(1) & 0xFF

                if key == 27: break
                if key == ord("r"):
                    obs, info = env.reset()
                    controller.reset_state()
                    for _ in range(12): env.step(np.array([0.0, 0.16], dtype=np.float32))
                    continue

            if terminated or truncated:
                print("Episode ended. Resetting...")    
                obs, info = env.reset()
                controller.reset_state()
                for _ in range(12): env.step(np.array([0.0, 0.16], dtype=np.float32))

    finally:
        env.close()
        controller.close_csv()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()