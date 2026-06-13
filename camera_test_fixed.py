import cv2

# Try default camera
cap = cv2.VideoCapture(0)

# Check if camera opened
if not cap.isOpened():
    print("Cannot open camera")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    # Resize window for visibility
    frame = cv2.resize(frame, (640, 480))

    # Show the video
    cv2.imshow("Smart Lens - Camera Test", frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
