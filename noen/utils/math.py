from math import dist

def point_distance(point, line_start, line_end):
    x, y = point
    x1, y1 = line_start
    x2, y2 = line_end
    a = x - x1
    b = y - y1
    c = x2 - x1
    d = y2 - y1
    dot = a * c + b * d
    length_squared = c * c + d * d
    t = -1
    if length_squared != 0:
        t = dot / length_squared
    closest_point = []
    if t < 0:
        closest_point = line_start
    elif t > 1:
        closest_point = line_end
    else:
        closest_point = [x1 + t * c, y1 + t * d]
    return dist(point, closest_point)

def dot_product(a, b):
    return sum(map(lambda x, y: x * y, a, b))