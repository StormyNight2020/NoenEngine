from operator import add
from typing import Dict, List, Optional, Tuple

import pymunk

from noen.general.event import Event

class NoenBody:
    def __init__(self, body: pymunk.Body, box: pymunk.Poly) -> None:
        self.body: pymunk.Body = body
        self.box: pymunk.Poly = box
        self.on_collide: Event[[NoenBody, NoenBody], None] = Event[[NoenBody, NoenBody], None]()
        self.on_separate: Event[[NoenBody, NoenBody], None] = Event[[NoenBody, NoenBody], None]()
        self.tags: List[str] = []

    @property
    def position(self) -> List[float]:
        return list(self.body.position)

    @position.setter
    def position(self, new_position: List[float]):
        if self.body.body_type == pymunk.Body.KINEMATIC:
            self.body.position = pymunk.Vec2d(*new_position)

    @property
    def velocity(self) -> List[float]:
        return list(self.body.velocity)

    @velocity.setter
    def velocity(self, new_velocity: List[float]):
        if self.body.body_type == pymunk.Body.KINEMATIC:
            self.body.velocity= pymunk.Vec2d(*new_velocity)

    def add_tag(self, tag: str) -> None:
        if tag not in self.tags:
            self.tags.append(tag)

    def remove_tag(self, tag: str) -> None:
        if tag in self.tags:
            self.tags.remove(tag)

    def has_tag(self, tag: str) -> bool:
        return tag in self.tags


class PhysicsManager:
    def __init__(self, gravity: Tuple[float, float] = (0, 0)) -> None:
        self.space: pymunk.Space = pymunk.Space()
        self.space.gravity = gravity
        self.shapes: Dict[pymunk.Shape, NoenBody] = dict()
        handler: pymunk.CollisionHandler = self.space.add_default_collision_handler()
        handler.data['get_body_from_shape'] = lambda shape: self.shapes.get(shape)
        handler.begin = lambda arbiter, space, data: self.on_collision_begin(arbiter, space, data)
        handler.separate= lambda arbiter, space, data: self.on_collision_end(arbiter, space, data)

    def set_gravity(self, x: float, y: float) -> None:
        self.space.gravity = (x, y)

    def add_body(self, position: Optional[List[float]] = None, dimensions: Optional[List[float]] = None, body_type: int = pymunk.Body.KINEMATIC) -> NoenBody:
        """create a body and add it to the space"""
        position = position or [0, 0]
        dimensions = dimensions or [1, 1]

        body=pymunk.Body(body_type=body_type, mass=1, moment=float('inf'))
        body.position = pymunk.Vec2d(*position)
        box=pymunk.Poly.create_box(body=body, size=pymunk.Vec2d(*dimensions))

        if body_type != pymunk.Body.STATIC:
            self.space.add(body, box)
        else:
            body = self.space.static_body
            box = pymunk.Segment(body=body, a=pymunk.Vec2d(*position), b=pymunk.Vec2d(*list(map(add, position, dimensions))), radius=1)
            self.space.add(box)

        noen_body = NoenBody(body=body, box=box)
        self.shapes[box] = noen_body

        return noen_body

    def remove_body(self, body: NoenBody):
        self.space.remove(body.body, body.box)
        self.shapes.pop(body.box)

    def cast(self, start: Tuple[float, float], end: Tuple[float, float]) -> List[NoenBody]:
        bodies: List[NoenBody] = []

        for shape in self.space.bb_query(pymunk.BB(*start, *end), pymunk.ShapeFilter()):
            body = self.shapes.get(shape)
            if body:
                bodies.append(body)

        return bodies

    def on_collision_begin(self, arbiter: pymunk.Arbiter, space: pymunk.Space, data):
        shape1, shape2 = arbiter.shapes
        shape1, shape2 = data['get_body_from_shape'](shape1), data['get_body_from_shape'](shape2)
        shape1.on_collide.evoke(shape2)
        shape2.on_collide.evoke(shape1)
        return True

    def on_collision_end(self, arbiter: pymunk.Arbiter, space: pymunk.Space, data):
        shape1, shape2 = arbiter.shapes
        shape1, shape2 = data['get_body_from_shape'](shape1), data['get_body_from_shape'](shape2)
        shape1.on_separate.evoke(shape2)
        shape2.on_separate.evoke(shape1)

    def objects_at(self, position: Tuple[float, float], distance: int = 0, exclude=None) -> List[NoenBody]:
        bodies = []

        for query in self.space.point_query(point=position, max_distance=distance, shape_filter=pymunk.shape_filter.ShapeFilter()):
            if query.shape:
                body = self.shapes.get(query.shape)
                if body is not None and (not exclude or body is not exclude):
                    bodies.append(body)

        return bodies

    def update(self) -> None:
        self.space.step(0.016)