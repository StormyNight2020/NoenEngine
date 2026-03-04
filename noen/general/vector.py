from math import floor, sqrt
from numbers import Number


class Vector:
    def __init__(self, x=0, y=0, z=0):
        if not isinstance(x, Number): raise TypeError(f"x must be a number, got {type(x)}")
        if not isinstance(y, Number): raise TypeError(f"y must be a number, got {type(y)}")
        if not isinstance(z, Number): raise TypeError(f"z must be a number, got {type(z)}")
        self.x = x
        self.y = y
        self.z = z

    @classmethod
    def from_tuple(cls, value):
        if len(value) >= 3: return cls(value[0], value[1], value[2])
        elif len(value) >= 2: return cls(value[0], value[1])
        else: return cls(value[0])


    @property
    def is_empty(self):
        return self.x == 0 and self.y == 0 and self.z == 0

    @property
    def length(self):
        return sqrt(self.x**2+self.y**2+self.z**2)

    @property
    def min(self):
        if self.x <= self.y:
            if self.x <= self.z: return self.x
            else: return self.z
        elif self.y <= self.z: return self.y
        else: return self.z

    @property
    def min_index(self):
        if self.x <= self.y:
            if self.x <= self.z: return 0
            else: return 2
        elif self.y <= self.z: return 1
        else: return 2

    @property
    def max(self):
        if self.x >= self.y:
            if self.x >= self.z: return self.x
            else: return self.z
        elif self.y >= self.z: return self.y
        else: return self.z

    @property
    def max_index(self):
        if self.x >= self.y:
            if self.x >= self.z: return 0
            else: return 2
        elif self.y >= self.z: return 1
        else: return 2

    @property
    def floor(self):
        return Vector(floor(self.x), floor(self.y), floor(self.z))

    @property
    def positive(self):
        return Vector(abs(self.x), abs(self.y), abs(self.z))

    @property
    def rounded(self):
        return Vector(round(self.x), round(self.y), round(self.z))

    @property
    def tuple(self):
        return (self.x, self.y, self.z)

    def normalize(self):
        if not self.is_empty:
            current_length = self.length
            self.x /= current_length
            self.y /= current_length
            self.z /= current_length

    def __add__(self, value):
        if isinstance(value, tuple):
            value = Vector.from_tuple(value)
        if isinstance(value, Vector):
            return Vector(self.x+value.x, self.y+value.y, self.z+value.z)
        value_type = str(type(value))
        raise TypeError(f"Unsupported type: {value_type}")

    def __iadd__(self, value):
        if isinstance(value, tuple):
            value = Vector.from_tuple(value)
        if isinstance(value, Vector):
            self.x += value.x
            self.y += value.y
            self.z += value.z
            return self
        raise TypeError(f"Unsupported type: {type(value)}")

    def __mul__(self, value):
        if isinstance(value, int) or isinstance(value, float):
            return Vector(self.x*value, self.y*value, self.z*value)
        if isinstance(value, Vector):
            return Vector(self.x*value.x, self.y*value.y, self.z*value.z)
        value_type = str(type(value))
        raise TypeError(f"Unsupported type: {value_type}")

    def __imul__(self, value):
        if isinstance(value, int) or isinstance(value, float):
            self.x *= value
            self.y *= value
            self.z *= value
            return self
        raise TypeError(f"Unsupported type: {type(value)}")

    def dot(self, vector):
        """returns the dot product of the two vectors"""
        return (self.x*vector.x)+(self.y*vector.y)+(self.z*vector.z)

    def __sub__(self, value):
        if isinstance(value, tuple):
            value = Vector.from_tuple(value)
        if isinstance(value, Vector):
            return Vector(self.x-value.x, self.y-value.y, self.z-value.z)
        value_type = str(type(value))
        raise TypeError(f"Unsupported type: {value_type}")

    def __isub__(self, value):
        if isinstance(value, tuple):
            value = Vector.from_tuple(value)
        if isinstance(value, Vector):
            self.x -= value.x
            self.y -= value.y
            self.z -= value.z
            return self
        raise TypeError(f"Unsupported type: {type(value)}")

    def __truediv__(self, value):
        if isinstance(value, int) or isinstance(value, float):
            return Vector(self.x/value, self.y/value, self.z/value)
        if isinstance(value, Vector):
            return Vector(self.x/value.x, self.y/value.y, self.z/value.z)
        value_type = str(type(value))
        raise TypeError(f"Unsupported type: {value_type}")

    def __itruediv__(self, value):
        if isinstance(value, int) or isinstance(value, float):
            self.x /= value
            self.y /= value
            self.z /= value
            return self
        raise TypeError(f"Unsupported type: {type(value)}")

    def __lt__(self, object):
        if isinstance(object, Vector):
            return all([self[i] < object[i] for i in range(3)])
        else:
            value_type = str(type(object))
            raise TypeError(f"Unsupported type: {value_type}")

    def __le__(self, object):
        if isinstance(object, Vector):
            return all([self[i] <= object[i] for i in range(3)])
        else:
            value_type = str(type(object))
            raise TypeError(f"Unsupported type: {value_type}")

    def __gt__(self, object):
        if isinstance(object, Vector):
            return all([self[i] > object[i] for i in range(3)])
        else:
            value_type = str(type(object))
            raise TypeError(f"Unsupported type: {value_type}")

    def __ge__(self, object):
        if isinstance(object, Vector):
            return all([self[i] >= object[i] for i in range(3)])
        else:
            value_type = str(type(object))
            raise TypeError(f"Unsupported type: {value_type}")

    def __eq__(self, object):
        if isinstance(object, Vector):
            return self.x == object.x and self.y == object.y and self.z == object.z
        elif object == None: return False
        object_type = str(type(object))
        raise TypeError(f"Unsupported type: {object_type}")

    def __iter__(self):
        yield self.x
        yield self.y
        yield self.z

    def __getitem__(self, key):
        if isinstance(key, int):
            if key == 0: return self.x
            elif key == 1: return self.y
            elif key == 2: return self.z
            else: return None
        key_type = str(type(key))
        raise TypeError(f"Unsupported type: {key_type}")

    def __setitem__(self, key, value):
        if isinstance(key, int):
            if isinstance(value, Number):
                if key == 0: self.x = value
                elif key == 1: self.y = value
                elif key == 2: self.z = value
        else:
            key_type = type(key).__name__
            raise TypeError(f"Unsupported type: {key_type}")

    def __repr__(self):
        return f"{self.x} ,{self.y}, {self.z}"