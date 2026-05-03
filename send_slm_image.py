import cv2
import numpy as np
import os
from screeninfo import get_monitors

# === 設定 ===
IMAGE_FOLDER = r"C:\Users\yabyh\myPythonProject\slm-sdk\amplitude"  
# IMAGE_FOLDER = r"C:\Users\yabyh\myPythonProject\Dataset\SR\zero_inserted\sqrt"
#IMAGE_FOLDER = 'dataset256/val/input_sqrt'
MOVE_STEP = 20
ZOOM_STEP = 1.05

# === 螢幕設定 ===
monitors = get_monitors()
if len(monitors) < 2:
    print("找不到第二個螢幕，請確認已延伸桌面")
    #exit()

screen = monitors[1]
screen_width, screen_height = screen.width, screen.height
screen_x, screen_y = screen.x, screen.y

# === 載入所有圖片 ===
image_paths = [os.path.join(IMAGE_FOLDER, f) for f in sorted(os.listdir(IMAGE_FOLDER)) if f.lower().endswith(('.jpg', '.png', '.jpeg'))]
if not image_paths:
    print("沒有找到圖片")
    exit()

current_index = 0
dragging = False
start_drag = (0, 0)
# offset_x, offset_y =728, 429
offset_x, offset_y =0, 0
scale =0.9519904761904762

def load_image(index):
    global img_orig, img_w, img_h, offset_x, offset_y, scale
    img_orig = cv2.imread(image_paths[index])
    if img_orig is None:
        print(f"圖片載入失敗：{image_paths[index]}")
        exit()
    img_h, img_w = img_orig.shape[:2]
    disp_w = int(img_w * scale)
    disp_h = int(img_h * scale)
    print(f"圖片尺寸: {img_w}x{img_h} | 顯示尺寸: {disp_w}x{disp_h} | scale={scale:.4f}")
    #scale = 1.0
    #center_image()

def center_image():
    global offset_x, offset_y, scale
    disp_w = int(img_w * scale)
    disp_h = int(img_h * scale)
    offset_x = (screen_width - disp_w) // 2
    offset_y = (screen_height - disp_h) // 2

def render():
    img = cv2.resize(img_orig, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = img.shape[:2]
    canvas = np.zeros((screen_height, screen_width, 3), dtype=np.uint8)

    x_start = max(0, -offset_x)
    y_start = max(0, -offset_y)
    x_end = min(w, screen_width - offset_x)
    y_end = min(h, screen_height - offset_y)

    cx_start = max(0, offset_x)
    cy_start = max(0, offset_y)
    cx_end = cx_start + (x_end - x_start)
    cy_end = cy_start + (y_end - y_start)

    if x_end > x_start and y_end > y_start:
        canvas[cy_start:cy_end, cx_start:cx_end] = img[y_start:y_end, x_start:x_end]

    return canvas

def mouse_callback(event, x, y, flags, param):
    global dragging, start_drag, offset_x, offset_y
    if event == cv2.EVENT_LBUTTONDOWN:
        dragging = True
        start_drag = (x, y)
    elif event == cv2.EVENT_MOUSEMOVE and dragging:
        dx = x - start_drag[0]
        dy = y - start_drag[1]
        offset_x += dx
        offset_y += dy
        start_drag = (x, y)
    elif event == cv2.EVENT_LBUTTONUP:
        dragging = False

# === 初始化視窗 ===
cv2.namedWindow("Projection", cv2.WINDOW_NORMAL)
cv2.moveWindow("Projection", screen_x, screen_y)
cv2.resizeWindow("Projection", screen_width, screen_height)
cv2.setWindowProperty("Projection", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
#cv2.setMouseCallback("Projection", mouse_callback)

# === 載入第一張圖 ===
load_image(current_index)

while True:
    frame = render()
    cv2.imshow("Projection", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == 27:  # ESC
        break
    elif key == ord('+') or key == ord('='):
        scale *= ZOOM_STEP
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
        #center_image()
    elif key == ord('-') or key == ord('_'):
        scale /= ZOOM_STEP
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
        #center_image()
    elif key == ord('n'):  # left arrow
        current_index = (current_index - 1) % len(image_paths)
        load_image(current_index)
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord('m'):  # right arrow
        current_index = (current_index + 1) % len(image_paths)
        load_image(current_index)
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    if key == ord("w"):  # Move up
        offset_y -= 10
    elif key == ord("s"):  # Move down
        offset_y += 10
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord("a"):  # Move left
        offset_x -= 10
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord("d"):  # Move right
        offset_x += 10
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord("i"):  # Smaller move up
        offset_y -= 1
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord("k"):  # Smaller move down
        offset_y += 1
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord("j"):  # Smaller move left
        offset_x -= 1
        print(f"(x, y)=({offset_x}, {offset_y}), index={current_index}, scale={scale}")
    elif key == ord("l"):  # Smaller move right
        offset_x += 1


cv2.destroyAllWindows()
