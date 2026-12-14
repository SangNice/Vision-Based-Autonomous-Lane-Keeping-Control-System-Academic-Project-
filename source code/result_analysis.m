clc; clear; close all;

%% ĐỌC DỮ LIỆU
opts = detectImportOptions('run_log_1.csv');
data = readtable('run_log_1.csv', opts);
step = data{:, 1};
steering = data{:, 5};
throttle = data{:, 6};
cte = data{:, 10};
speed = data{:,11};
pos_x = data{:, 14};
pos_z = data{:, 16};
%% TÍNH TOÁN 

% sai số CTE
mae_cte = mean(abs(cte));
rmse_cte = sqrt(mean(cte.^2));
max_cte = max(abs(cte));

% steering
mean_abs_steering = mean(abs(steering));
max_abs_steering = max(abs(steering));

% throttle
mean_throttle = mean(throttle);
min_throttle = min(throttle);
max_throttle = max(throttle);

alpha = 0.1;
cte_smoothed = zeros(size(cte));
cte_smoothed(1) = cte(1);

for k = 2:length(cte)
    cte_smoothed(k) = alpha * cte(k) + (1 - alpha) * cte_smoothed(k-1);
end

%% HIỂN THỊ KẾT QUẢ
fprintf('\n1. Chỉ số sai số bám làn:\n');
fprintf('   - MAE CTE: %.4f\n', mae_cte);
fprintf('   - RMSE CTE: %.4f\n', rmse_cte);
fprintf('   - CTE lớn nhất: %.4f\n', max_cte);

fprintf('\n2. Chỉ số góc lái:\n');
fprintf('   - Steering trung bình tuyệt đối: %.4f\n', mean_abs_steering);
fprintf('   - Steering lớn nhất tuyệt đối: %.4f\n', max_abs_steering);

fprintf('\n3. Chỉ số tốc độ:\n');
fprintf('   - Throttle trung bình: %.4f\n', mean_throttle);
fprintf('   - Throttle nhỏ nhất: %.4f\n', min_throttle);
fprintf('   - Throttle lớn nhất: %.4f\n', max_throttle);


%% 4. VẼ ĐỒ THỊ

figure('Name', 'Phân tích kết quả điều khiển xe', ...
       'Position', [100, 100, 1100, 800]);

% Đồ thị 1: CTE và CTE sau lọc
subplot(3,1,1);
plot(step, cte, 'Color', [0.7 0.7 0.7], 'LineWidth', 1); hold on;
plot(step, cte_smoothed, 'r-', 'LineWidth', 1.5);
yline(0, 'k--', 'LineWidth', 1);
grid on;
title('Sai số bám làn CTE và xu hướng sau lọc LPF');
xlabel('Step');
ylabel('CTE');
legend('CTE gốc', 'CTE sau lọc LPF');

% Đồ thị 2: Steering 
subplot(3,1,2);
plot(step, steering, 'b-', 'LineWidth', 1.2);
yline(0, 'k--', 'LineWidth', 1);
grid on;
title('Tín hiệu góc lái Steering theo thời gian');
xlabel('Step');
ylabel('Steering');

% Đồ thị 3: Throttle 

subplot(3,1,3);
plot(step, throttle, 'm-', 'LineWidth', 1.2);
grid on;
title('Tín hiệu tốc độ Throttle theo thời gian');
xlabel('Step');
ylabel('Throttle');

figure('Name', 'Phân tích chiến thuật chạy xe');
scatter(pos_x, pos_z, 15, speed, 'filled'); 
colormap('jet');
colorbar; 
axis equal; grid on;

title('Bản đồ nhiệt: Vị trí và Tốc độ thực tế của xe');
xlabel('Tọa độ X (Metres)');
ylabel('Tọa độ Z (Metres)');
h = colorbar;
ylabel(h, 'Vận tốc thực tế (m/s)');
