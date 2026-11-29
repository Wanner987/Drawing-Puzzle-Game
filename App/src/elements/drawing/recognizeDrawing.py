import math
from collections.abc import Sequence

from ..eventManager import EventManager
from .regocnizableShapes import Direction, Point, RecognizedShape


class recognizeDrawing:
    @staticmethod
    def _angle_degrees(dx: float, dy: float) -> Direction:
        return math.degrees(math.atan2(dy, dx)) % 360

    def distance(self, p1: Point, p2: Point) -> float:
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    def path_length(self, points: Sequence[Point]) -> float:
        return sum(
            self.distance(points[index - 1], points[index])
            for index in range(1, len(points))
        )

    def resample_points(
        self, points: Sequence[Point], n: int = 64
    ) -> list[Point]:
        if n < 2:
            raise ValueError("n must be at least 2")
        if not points:
            return []

        normalized_points = [
            (float(point[0]), float(point[1])) for point in points
        ]
        distinct_points = [normalized_points[0]]
        for point in normalized_points[1:]:
            if point != distinct_points[-1]:
                distinct_points.append(point)

        if len(distinct_points) == 1:
            return [distinct_points[0]] * n

        cumulative_lengths = [0.0]
        for start, end in zip(distinct_points, distinct_points[1:]):
            cumulative_lengths.append(
                cumulative_lengths[-1] + self.distance(start, end)
            )

        total_length = cumulative_lengths[-1]
        interval = total_length / (n - 1)
        resampled = [distinct_points[0]]
        segment_index = 1

        for sample_index in range(1, n - 1):
            target_length = interval * sample_index
            while cumulative_lengths[segment_index] < target_length:
                segment_index += 1

            segment_start = distinct_points[segment_index - 1]
            segment_end = distinct_points[segment_index]
            segment_length = (
                cumulative_lengths[segment_index]
                - cumulative_lengths[segment_index - 1]
            )
            ratio = (
                target_length - cumulative_lengths[segment_index - 1]
            ) / segment_length
            resampled.append(
                (
                    segment_start[0]
                    + ratio * (segment_end[0] - segment_start[0]),
                    segment_start[1]
                    + ratio * (segment_end[1] - segment_start[1]),
                )
            )

        resampled.append(distinct_points[-1])
        return resampled

    def recognize(
        self, points: Sequence[Point]
    ) -> RecognizedShape | None:
        original_points = tuple(
            (float(point[0]), float(point[1])) for point in points
        )
        if len(original_points) < 2:
            return None

        stroke_length = self.path_length(original_points)
        if stroke_length == 0:
            return None

        sampled_points = self.resample_points(original_points)
        start = sampled_points[0]
        end = sampled_points[-1]
        endpoint_distance = self.distance(start, end)

        min_x = min(point[0] for point in original_points)
        min_y = min(point[1] for point in original_points)
        max_x = max(point[0] for point in original_points)
        max_y = max(point[1] for point in original_points)
        width = max_x - min_x
        height = max_y - min_y
        bounds = (min_x, min_y, width, height)
        center = (min_x + width / 2, min_y + height / 2)
        diagonal = math.hypot(width, height)
        if diagonal == 0:
            return None

        straightness = endpoint_distance / stroke_length
        shape: RecognizedShape | None = None

        if straightness >= 0.90:
            dx = end[0] - start[0]
            dy = end[1] - start[1]
            direction = self._angle_degrees(dx, dy)

            shape = RecognizedShape(
                kind="line",
                points=original_points,
                center=center,
                bounds=bounds,
                direction=direction,
            )
        else:
            aspect_ratio = min(width, height) / max(width, height)
            closure_ratio = endpoint_distance / diagonal
            radial_distances = [
                self.distance(point, center) for point in sampled_points
            ]
            average_radius = sum(radial_distances) / len(radial_distances)
            radial_variation = (
                math.sqrt(
                    sum(
                        (radius - average_radius) ** 2
                        for radius in radial_distances
                    )
                    / len(radial_distances)
                )
                / average_radius
                if average_radius > 0
                else math.inf
            )

            if (
                closure_ratio <= 0.20
                and aspect_ratio >= 0.65
                and radial_variation <= 0.25
            ):
                shape = RecognizedShape(
                    kind="circle",
                    points=original_points,
                    center=center,
                    bounds=bounds,
                    radius=average_radius,
                )
            elif endpoint_distance / stroke_length < 0.75:
                midpoint = sampled_points[len(sampled_points) // 2]
                endpoint_center_x = (start[0] + end[0]) / 2
                endpoint_center_y = (start[1] + end[1]) / 2
                dx = midpoint[0] - endpoint_center_x
                dy = midpoint[1] - endpoint_center_y

                if math.hypot(dx, dy) > 0.1 * diagonal:
                    shape = RecognizedShape(
                        kind="u",
                        points=original_points,
                        center=center,
                        bounds=bounds,
                        direction=self._angle_degrees(-dx, -dy),
                    )

        if shape is not None:
            EventManager.shapeRecognized(shape)
        return shape

    def drawingCenter(self, points: Sequence[Point]) -> Point:
        if not points:
            raise ValueError("Cannot find the center of an empty drawing")
        return (
            sum(point[0] for point in points) / len(points),
            sum(point[1] for point in points) / len(points),
        )
