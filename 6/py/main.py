import dataclasses
import re
from collections import defaultdict
from collections.abc import Generator
from enum import IntEnum
from functools import reduce
from pathlib import Path
from typing import Any

PATH_TO_FILE = Path("../input/input.txt")

type Connection = tuple[int, int]


@dataclasses.dataclass
class LightItem:
    value: int
    connections: list[LightItem] = dataclasses.field(default_factory=list)
    position: Position | None = None

    def connect(self, another: LightItem) -> LightItem:
        if another.value == self.value:
            return self

        if all(i.value != another.value for i in self.connections):
            return LightItem(
                self.value,
                position=self.position,
                connections=[*self.connections, another],
            )
        return self

    def has_connection_with(self, another: LightItem | None):
        if another is None:
            return False
        for i in self.connections:
            if i.value == another.value:
                return True
        return False

    def get_common_connections(self, another: LightItem):
        connections = []
        for i in self.connections:
            if i.has_connection_with(another):
                connections.append(i)
        return connections

    def print(self):
        print(f"value {self.value}")
        print("conns ", [i.value for i in self.connections])
        print()


@dataclasses.dataclass()
class LightsContainer:
    light_items: list[LightItem] = dataclasses.field(default_factory=list)

    def find_container_by_value(self, val: int) -> LightItem | None:
        for container in self.light_items:
            if container.value == val:
                return container

    def find_connections_by_item(self, search: LightItem) -> list[LightItem]:
        found_items = []
        for container in self.light_items:
            for light_item in container.connections:
                if light_item.value == search.value:
                    found_items.append(container)
        return found_items

    def append_connection_to_light(
        self, old_item: LightItem, new_item: LightItem
    ) -> None:
        for index, i in enumerate(self.light_items):
            if i.value == old_item.value:
                self.light_items[index].connect(new_item)
                break


@dataclasses.dataclass(frozen=True)
class Position:
    x: int
    y: int

    def translate(self, x: int | None = None, y: int | None = None) -> Position:
        return Position(
            x=self.x if x is None else self.x + x, y=self.y if y is None else self.y + y
        )


@dataclasses.dataclass()
class LightsGrid:
    container: LightsContainer
    grid: dict[Position, LightItem] = dataclasses.field(default_factory=dict)

    def find_position_by_value(self, search: int):
        for position, val in self.grid.items():
            if val.value == search:
                return position

    def is_within_bounds(self, position: Position):
        _, bottom_right, _, top_right = self.get_edges()
        if position.x > top_right.x or position.x < 0:
            return False
        return not (position.y > bottom_right.y or position.y < 0)

    def get_area(self, center_position: Position, size: int) -> list[LightItem | None]:
        positions: list[LightItem | None] = []

        for x in range(-size // 2 + 1, size // 2 + 1):
            for y in range(-size // 2 + 1, size // 2 + 1):
                search_pos = center_position.translate(x, y)
                if not self.is_within_bounds(search_pos):
                    raise ValueError(f"Coordinates {search_pos} is outside the grid")
                item = self.get_by_position(search_pos)
                positions.append(item)
        return positions

    def get_neighbours(
        self, position: Position
    ) -> list[tuple[Position, LightItem | None]]:
        positions = [
            position.translate(y=1),
            position.translate(y=-1),
            position.translate(x=-1),
            position.translate(x=1),
        ]

        neighbours = [
            (i, self.get_by_position(i)) for i in positions if self.is_within_bounds(i)
        ]
        return neighbours

    def get_edges(self):
        top_left = Position(0, 0)
        # pyrefly: ignore[missing-attribute]
        x = max([i.position.x for i in self.grid.values()])
        # pyrefly: ignore[missing-attribute]
        y = max([i.position.y for i in self.grid.values()])
        bottom_right = Position(x, y)
        bottom_left = Position(0, y)
        top_right = Position(x, 0)

        return top_left, bottom_right, bottom_left, top_right

    def get_center(self) -> Position:
        left_top, bottom_right, *_ = self.get_edges()
        middle_x = abs(bottom_right.x - left_top.x) // 2
        middle_y = abs(bottom_right.y - left_top.y) // 2
        return Position(middle_x, middle_y)

    def get_by_position(self, pos: Position) -> LightItem | None:
        return self.grid.get(pos)

    def insert(self, light: LightItem):
        if light.position is None:
            raise ValueError("Position is not provided")
        if light not in self.grid.values():
            self.grid[light.position] = light

    def _fill_at(self, position: Position):
        light_neighbours = self.get_neighbours(position)
        neighbours_connections = [
            light.connections for _, light in light_neighbours if light is not None
        ]
        candidates_sets = []
        for con in neighbours_connections:
            candidates_sets.append(
                {light.value if light is not None else 0 for light in con}
            )
        if len(candidates_sets) == 0:
            raise Exception(f"TODO: Handle no candidates left for position {position}")

        item = reduce(lambda acc, cur: acc.intersection(cur), candidates_sets)
        picked = item.pop()
        new_light = self.container.find_container_by_value(picked)
        if new_light is None:
            raise Exception(f"Light with value {picked} was not found in container")
        new_light.position = position
        self.insert(new_light)
        other_connections = [
            i
            for i in new_light.connections
            if i.value not in [j[1].value for j in light_neighbours if j[1] is not None]
        ]
        if len(other_connections) == 1:
            neighbours_position = next(i[0] for i in light_neighbours if i[1] is None)
            missing = other_connections[0]
            new_light = self.container.find_container_by_value(missing.value)
            if new_light is None:
                raise Exception(f"Light with value {picked} was not found in container")
            new_light.position = neighbours_position
            self.insert(new_light)
            others_neighbours = self.get_neighbours(neighbours_position)
            for pos, light in others_neighbours:
                if light is None:
                    continue
                for other_pos, other_cons in others_neighbours:
                    if other_cons is not None:
                        continue
                    grid_vals = [
                        i[1].value
                        for i in self.get_neighbours(other_pos)
                        if i[1] is not None
                    ]
                    if len(grid_vals) != 3:
                        continue

                    self._fill_at(other_pos)

    def get_to_populate(self, position: Position):
        new_positions = [
            position
            for position, _ in self.get_neighbours(position)
            if position not in self.grid
        ]
        return new_positions

    def get_outward_position(self, position: Position) -> Position:
        center = self.get_center()
        if center.y < position.y:
            return position.translate(y=1)
        if center.y > position.y:
            return position.translate(y=-1)
        if center.x > position.x:
            return position.translate(x=1)
        if center.x < position.x:
            return position.translate(x=-1)
        return position

    def populate(self):
        starting_position = self.get_center()
        initial_neighbours = self.get_neighbours(starting_position)
        nones = set[Position]()
        for initial_position, initial_light in initial_neighbours:
            if initial_light is not None:
                continue
            self._fill_at(initial_position)
        for initial_position, _ in initial_neighbours:

            for i in self.get_to_populate(initial_position):
                nones.add(i)
        while len(nones) > 0:
            new_nones = set()
            for none_position in nones:
                self._fill_at(none_position)

                for i in self.get_to_populate(none_position):
                    new_nones.add(i)

            nones = new_nones

    def print(self):
        _, bottom_right, *_ = self.get_edges()
        for y in range(bottom_right.y + 1):
            items_at_row = [
                i.value if i is not None else 0
                for i in [
                    self.get_by_position(Position(x, y))
                    for x in range(bottom_right.x + 1)
                ]
            ]
            for it in items_at_row:
                print(str(it).center(3), end=" ")
            print()


def normalize(input: str) -> dict[int, set[int]]:
    connections: dict[int, set[int]] = defaultdict(set)

    for line in input.splitlines():
        values = [int(i) for i in re.split(r"[-,]", line)]

        if not values:
            continue

        first, *others = values

        for value in others:
            connections[first].add(value)
            connections[value].add(first)

    return dict(connections)


def task(input: str):

    connections: dict[int, set[int]] = normalize(input)

    for main_key, main_val in connections.items():
        for key, val in connections.items():
            if key == main_key:
                continue
            if main_key in val:
                main_val.add(key)
    lights = []
    for key, val in connections.items():
        lights.append(LightItem(key, [LightItem(i) for i in val]))
    lights_container = LightsContainer(lights)
    seen = set()

    def get_diagonal(
        initial: LightItem = lights[0],
        sequence: list[LightItem] = [],
        prev_connections: list[LightItem] = [],
    ) -> Generator[LightItem, Any]:
        seen.add(initial.value)
        new_seq = [*sequence]
        if initial not in sequence:
            new_seq.append(initial)
        base_connections = [
            *filter(
                lambda x: x.value not in [i.value for i in new_seq],
                (
                    initial.connections
                    or lights_container.find_connections_by_item(initial)
                ),
            )
        ]

        prev = {j.value for j in prev_connections}
        new = [i for i in base_connections if i.value not in prev]
        number_sets = []
        if len(new) == 0:
            return
        for i in new:
            cont = lights_container.find_container_by_value(i.value)
            if cont is None:
                raise Exception("Something went wrong")

            t = {
                jk.value
                for jk in cont.connections
                if jk.value != initial.value and jk.value not in new_seq
            }
            number_sets.append(t)

        if len(number_sets) == 0:
            return
        commons = reduce(lambda acc, cur: acc.intersection(cur), number_sets)

        try:
            first_val = commons.pop()
            new_container = lights_container.find_container_by_value(first_val)
            if new_container is None:
                yield LightItem(first_val, [])
                return
            yield new_container
            new_val = get_diagonal(new_container, new_seq, base_connections)
            yield from new_val
        except KeyError as e:
            print(e)
            raise e
        except Exception as e:
            print(e)
            raise e

    corners = [light for light in lights if len(connections[light.value]) == 2]
    bottom_right = corners[1]
    bottom_left = corners[2]

    right_diagonal = [bottom_right, *get_diagonal(bottom_right)]
    left_diagonal = [bottom_left, *get_diagonal(bottom_left)]

    size = len(right_diagonal)

    grid = LightsGrid(lights_container)
    for index, i in enumerate(right_diagonal):
        new_pos = Position(size - index - 1, size - index - 1)
        i.position = new_pos
        grid.insert(i)
    for index, i in enumerate(left_diagonal):
        new_pos = Position(index, size - index - 1)
        i.position = new_pos
        grid.insert(i)
    print()
    grid.populate()
    print(grid.find_position_by_value(2026))

    return right_diagonal[len(right_diagonal) // 2].value


def main():
    input = PATH_TO_FILE.read_text().strip()
    res = task(input)


if __name__ == "__main__":
    main()
