import numpy as np
from sensor_msgs.msg import Image

def imgmsg_to_numpy(msg):
    if msg.encoding not in ['bgr8', 'rgb8']:
        return None
    img = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, -1)
    if msg.encoding == 'rgb8':
        return img[:, :, ::-1].copy()
    return img

def numpy_to_imgmsg(img, header, encoding='bgr8'):
    msg = Image(header=header, height=img.shape[0], width=img.shape[1], encoding=encoding)
    msg.is_bigendian = 0
    msg.step = img.shape[1] * img.shape[2]
    msg.data = img.tobytes()
    return msg
