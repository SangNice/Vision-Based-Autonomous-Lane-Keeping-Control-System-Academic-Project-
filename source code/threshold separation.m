clc; clear; close all;

%% 1. ĐỌC DỮ LIỆU 
opts = detectImportOptions('run_log_1.csv');
data = readtable('run_log_1.csv', opts);

% Tách dữ liệu vạch vàng 
yellow_data = data(strcmp(data.pixel_type, 'yellow'), :);
H_y = str2double(string(yellow_data.H));
S_y = str2double(string(yellow_data.S));
V_y = str2double(string(yellow_data.V));

% Loại bỏ các dòng có giá trị NaN
valid_idx = ~isnan(H_y) & ~isnan(S_y) & ~isnan(V_y);
H_y = H_y(valid_idx);
S_y = S_y(valid_idx);
V_y = V_y(valid_idx);
% -----------------------------------------------------------------------------

%% 2. VẼ ĐỒ THỊ SCATTER PLOT
figure('Position', [100, 100, 1100, 450]);

% Biểu đồ 1: Hue vs Saturation
subplot(1, 2, 1);
scatter(H_y, S_y, 25, 'filled', 'MarkerFaceColor', [0.9290 0.6940 0.1250], 'MarkerEdgeAlpha', 0.5);
xlabel('Hue (H)');
ylabel('Saturation (S)');
title('Scatter Plot: Hue vs Saturation (Vạch vàng)');
grid on;
xlim([0 180]); ylim([0 255]);

% Biểu đồ 2: Saturation vs Value
subplot(1, 2, 2);
scatter(S_y, V_y, 25, 'filled', 'MarkerFaceColor', [0.8500 0.3250 0.0980], 'MarkerEdgeAlpha', 0.5);
xlabel('Saturation (S)');
ylabel('Value (V)');
title('Scatter Plot: Saturation vs Value (Vạch vàng)');
grid on;
xlim([0 255]); ylim([0 255]);

%% TÍNH TOÁN NGƯỠNG THEO PHƯƠNG PHÁP PHÂN VỊ (PERCENTILE)
% dùng Percentile để loại bỏ các điểm nhiễu 

H_low  = round(prctile(H_y, 1));
H_high = round(prctile(H_y, 99));

S_low  = round(prctile(S_y, 2)); 
S_high = round(prctile(S_y, 100));

V_low  = round(prctile(V_y, 1));
V_high = round(prctile(V_y, 100));

%% KẾT QUẢ
fprintf('\n==================================================\n');
fprintf(' KẾT QUẢ PHÂN TÍCH NGƯỠNG HSV:\n');
fprintf('==================================================\n');
fprintf('YELLOW_LOW  = np.array([%d, %d, %d], dtype=np.uint8)\n', H_low, S_low, V_low);
fprintf('YELLOW_HIGH = np.array([%d, %d, %d], dtype=np.uint8)\n', H_high, S_high, V_high);
fprintf('==================================================\n');

% Tách dữ liệu của vạch trắng
white_data = data(strcmp(data.pixel_type, 'white'), :);

H_y = str2double(string(white_data.H));
S_y = str2double(string(white_data.S));
V_y = str2double(string(white_data.V));

valid_idx = ~isnan(H_y) & ~isnan(S_y) & ~isnan(V_y);
H_y = H_y(valid_idx);
S_y = S_y(valid_idx);
V_y = V_y(valid_idx);
% -----------------------------------------------------------------------------

%% 2. VẼ ĐỒ THỊ SCATTER PLOT
figure('Position', [100, 100, 1100, 450]);

% Biểu đồ 1: Hue vs Saturation
subplot(1, 2, 1);
scatter(H_y, S_y, 25, 'filled', 'MarkerFaceColor', [0.9290 0.6940 0.1250], 'MarkerEdgeAlpha', 0.5);
xlabel('Hue (H)');
ylabel('Saturation (S)');
title('Scatter Plot: Hue vs Saturation (Vạch trắng)');
grid on;
xlim([0 180]); ylim([0 255]);

% Biểu đồ 2: Saturation vs Value
subplot(1, 2, 2);
scatter(S_y, V_y, 25, 'filled', 'MarkerFaceColor', [0.8500 0.3250 0.0980], 'MarkerEdgeAlpha', 0.5);
xlabel('Saturation (S)');
ylabel('Value (V)');
title('Scatter Plot: Saturation vs Value (Vạch trắng)');
grid on;
xlim([0 255]); ylim([0 255]);

H_low  = round(prctile(H_y, 1));
H_high = round(prctile(H_y, 99));

S_low  = round(prctile(S_y, 2)); 
S_high = round(prctile(S_y, 100));

V_low  = round(prctile(V_y, 1));
V_high = round(prctile(V_y, 100));

%% KẾT QUẢ
fprintf('\n==================================================\n');
fprintf(' KẾT QUẢ PHÂN TÍCH NGƯỠNG HSV:\n');
fprintf('==================================================\n');
fprintf('WHITE_LOW  = np.array([%d, %d, %d], dtype=np.uint8)\n', H_low, S_low, V_low);
fprintf('WHITE_HIGH = np.array([%d, %d, %d], dtype=np.uint8)\n', H_high, S_high, V_high);
fprintf('==================================================\n');
