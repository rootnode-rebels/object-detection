import cv2
import numpy as np

def letterbox(im, new_shape=(320, 320), color=(114, 114, 114)):
    shape = im.shape[:2]
    if isinstance(new_shape, int):
        new_shape = (new_shape, new_shape)
    r = min(new_shape[0] / shape[0], new_shape[1] / shape[1])
    new_unpad = int(round(shape[1] * r)), int(round(shape[0] * r))
    dw, dh = (new_shape[1] - new_unpad[0]) / 2, (new_shape[0] - new_unpad[1]) / 2
    if shape[::-1] != new_unpad:
        im = cv2.resize(im, new_unpad, interpolation=cv2.INTER_LINEAR)
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    im = cv2.copyMakeBorder(im, top, bottom, left, right, cv2.BORDER_CONSTANT, value=color)
    return im, r, (dw, dh)

im = cv2.imread('test_person.jpg')
lb, r, (dw, dh) = letterbox(im, (320, 320))
net = cv2.dnn.readNetFromONNX('model_files/yolov8_assistive_92.onnx')
blob = cv2.dnn.blobFromImage(lb, 1.0/255.0, (320, 320), swapRB=True, crop=False)
net.setInput(blob)
outputs = net.forward()
preds = np.transpose(outputs[0], (1, 0))

scores = preds[:, 4:]
max_cids = np.argmax(scores, axis=1)
max_confs = scores[np.arange(len(scores)), max_cids]
mask = max_confs >= 0.40

valid_preds = preds[mask]
confs = max_confs[mask]
cids = max_cids[mask]

cx = valid_preds[:, 0]
cy = valid_preds[:, 1]
w = valid_preds[:, 2]
h = valid_preds[:, 3]

x1 = np.maximum(0, ((cx - 0.5 * w - dw) / r)).astype(int)
y1 = np.maximum(0, ((cy - 0.5 * h - dh) / r)).astype(int)
bw = (w / r).astype(int)
bh = (h / r).astype(int)

boxes = np.column_stack([x1, y1, bw, bh]).tolist()
indices = cv2.dnn.NMSBoxes(boxes, confs.tolist(), 0.40, 0.45)

with open('classes.txt') as f:
    classes = [l.strip() for l in f if l.strip()]

print(f"Results with letterbox at conf >= 0.40:")
for idx in indices.flatten():
    print(f"  {classes[cids[idx]]}: {confs[idx]*100:.1f}%")
