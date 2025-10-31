import cv2
import numpy as np
from collections import deque

# ASCII characters ordered by brightness
ASCII_CHARS = np.array(list("@%#*+=-:. "))

def frame_to_ascii(frame, scale=0.1, color=(0, 255, 0)):
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Resize smaller for ASCII mapping
    small = cv2.resize(gray, (0, 0), fx=scale, fy=scale)
    h, w = small.shape

    # Map brightness to ASCII indices
    idx = (small / 255 * (len(ASCII_CHARS) - 1)).astype(np.uint8)
    
    # Create blank black canvas
    ascii_img = np.zeros((h * 10, w * 10, 3), dtype=np.uint8)
    
    # Draw ASCII characters
    for i in range(h):
        for j in range(w):
            char = ASCII_CHARS[idx[i, j]]
            cv2.putText(ascii_img, char, (j * 10, i * 10 + 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, color, 1, cv2.LINE_AA)
    return ascii_img

# --- Initialize ---
cap = cv2.VideoCapture(0)
frame_buffer = deque(maxlen=60)
delay_frames = 30
recording = False
out = None

# Video writer setup
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
output_file = "mirror_clone_ascii_record.mp4"

print("Press ↑/↓ to adjust delay | 'r' to record | 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Mirror the live frame
    frame = cv2.flip(frame, 1)
    frame_buffer.append(frame.copy())

    # Generate delayed ASCII clone
    if len(frame_buffer) > delay_frames:
        clone_frame = frame_buffer[-delay_frames]
        ascii_clone = frame_to_ascii(clone_frame, scale=0.12, color=(0, 255, 0))
    else:
        ascii_clone = np.zeros_like(frame)

    # Match sizes for stacking
    ascii_clone = cv2.resize(ascii_clone, (frame.shape[1], frame.shape[0]))

    # Combine side-by-side
    combined = np.hstack((frame, ascii_clone))

    # Overlay labels
    cv2.putText(combined, "Live", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(combined, "ASCII Clone", (frame.shape[1] + 50, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # --- Recording ---
    if recording:
        if out is None:
            out = cv2.VideoWriter(output_file, fourcc, 30.0,
                                  (combined.shape[1], combined.shape[0]))
        out.write(combined)
        cv2.putText(combined, "Recording...", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    # Display window
    cv2.imshow("Mirror Clone - ASCII Cyberpunk Mode", combined)

    # --- Controls ---
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('r'):
        recording = not recording
        print("Recording:", "ON" if recording else "OFF")
        if not recording and out is not None:
            out.release()
            out = None
    elif key == 82:  # Up Arrow
        delay_frames = min(delay_frames + 5, len(frame_buffer))
        print("Delay:", delay_frames)
    elif key == 84:  # Down Arrow
        delay_frames = max(5, delay_frames - 5)
        print("Delay:", delay_frames)

# Cleanup
cap.release()
if out is not None:
    out.release()
cv2.destroyAllWindows()
