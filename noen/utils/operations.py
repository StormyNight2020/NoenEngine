def index_enum(enum, index):
    for i in enum:
        if i == index:
            return i
    return None

def clamp(num, min_value, max_value):
    num = max(min(num, max_value), min_value)
    return num