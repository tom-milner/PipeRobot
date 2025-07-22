import numpy as np
import cv2 as cv
 
# image_path = 'cam.png'
cap = cv.VideoCapture("bearing_test.mov")
if not cap.isOpened():
    print("Error: Could not open video file.")
    exit()

# Get frame width and height
frame_width = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
 
# Define the codec and create VideoWriter object
fourcc =  cv.VideoWriter_fourcc(*'mp4v')
out = cv.VideoWriter("output.mov", fourcc, 30.0, (frame_height, frame_width))
while True:
    ret, frame = cap.read()
    frame = cv.rotate(frame, cv.ROTATE_90_COUNTERCLOCKWISE)
    # cv.imwrite("frame.png", frame)
    
    if not ret:
        print("End of video or error occurred.")
        break
                
    
    # Blur image.
    blur_image = frame.copy()
    ksize = (10, 10)
    blur_image = cv.blur(blur_image, ksize)
    # cv.imwrite("blur.png", blur_image)

    # Define green color range in HSV
    hsv = cv.cvtColor(blur_image, cv.COLOR_BGR2HSV)
    lower_green = np.array([40, 40, 40])
    upper_green = np.array([80, 255, 255])

    # Create a mask for green color
    green_mask = cv.inRange(hsv, lower_green, upper_green)
    green_segment = cv.bitwise_and(blur_image, blur_image, mask=green_mask)
    # cv.imwrite("green.png", green_segment)

    # Convert masked image to grayscale and detect edges
    gray_green = cv.cvtColor(green_segment, cv.COLOR_BGR2GRAY)
    edges_green = cv.Canny(gray_green, 50, 150)
    # cv.imwrite("edges.png", edges_green)

    # # Detect corners in the green region only
    # green_corners = cv.goodFeaturesToTrack(edges_green, maxCorners=50, qualityLevel=0.1, minDistance=10)
    # green_corners = np.intp(green_corners)


    # Initiate FAST object with default values
    fast = cv.FastFeatureDetector_create()
    
    # find and draw the keypoints
    kp = fast.detect(edges_green,None)
    green_image_with_corners = cv.drawKeypoints(frame, kp, None, color=(255,0,0))

    # Draw dot on top left corner.
    # green_image_with_corners = frame.copy()
    # for corner in green_corners:
    #     x, y = corner.ravel()
    #     cv.circle(green_image_with_corners, (x, y), 5, (0, 0, 255), -1)

    # min_x_idx = green_corners.argmin(axis=0).ravel()[0]
    # top_left = green_corners[min_x_idx]
    # x, y = top_left.ravel()
    # cv.circle(green_image_with_corners, (x, y), 5, (0, 255, 0), -1)
 
    # Write the frame to the output video file
    # out.write(green_image_with_corners)
    # cv.imwrite("corners.png", green_image_with_corners)
 
    # # Display the frame
    cv.imshow("Frame", green_image_with_corners)
    out.write(green_image_with_corners)
    
    if cv.waitKey(1) & 0xFF == ord('q'):
        break
 


# Output the coordinates
# green_corner_coords = [tuple(corner.ravel()) for corner in green_corners]


# Release everything
cap.release()
out.release()
cv.destroyAllWindows()