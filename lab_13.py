import math

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"({self.x},{self.y})"

def inside(p, clip_edge):
    p1, p2 = clip_edge
    cross = (p2.x - p1.x) * (p.y - p1.y) - (p2.y - p1.y) * (p.x - p1.x)
    return cross >= 0


def intersect(p1, p2, clip_edge):
    p3, p4 = clip_edge
    denom = (p1.x - p2.x) * (p3.y - p4.y) - (p1.y - p2.y) * (p3.x - p4.x)
    if denom == 0:
        return None

    t = ((p1.x - p3.x) * (p3.y - p4.y) - (p1.y - p3.y) * (p3.x - p4.x)) / denom

    x = p1.x + t * (p2.x - p1.x)
    y = p1.y + t * (p2.y - p1.y)
    return Point(x, y)


def sutherland_hodgman(subject_polygon, clip_polygon):
    output_polygon = subject_polygon[:]

    for i in range(len(clip_polygon)):
        clip_edge = (clip_polygon[i], clip_polygon[(i + 1) % len(clip_polygon)])
        input_polygon = output_polygon
        output_polygon = []

        if not input_polygon:
            break

        s = input_polygon[-1]
        for e in input_polygon:
            s_inside = inside(s, clip_edge)
            e_inside = inside(e, clip_edge)

            if e_inside:
                if not s_inside:
                    inter = intersect(s, e, clip_edge)
                    if inter:
                        output_polygon.append(inter)
                output_polygon.append(e)
            elif s_inside:
                inter = intersect(s, e, clip_edge)
                if inter:
                    output_polygon.append(inter)
            
            s = e

    return output_polygon


class Edge:
    def __init__(self, y_min, y_max, x_min, slope):
        self.y_min = y_min
        self.y_max = y_max
        self.x_min = x_min
        self.slope = slope

    def __repr__(self):
        return f"Edge(y_min={self.y_min}, y_max={self.y_max}, x_min={self.x_min}, slope={self.slope:.2f})"


def build_edge_table(polygon):
    edges = []
    n = len(polygon)

    for i in range(n):
        p1 = polygon[i]
        p2 = polygon[(i + 1) % n]

        if p1.y == p2.y:
            continue

        if p1.y < p2.y:
            y_min = p1.y
            y_max = p2.y
            x_min = p1.x
        else:
            y_min = p2.y
            y_max = p1.y
            x_min = p2.x

        slope = (p2.x - p1.x) / (p2.y - p1.y)
        edges.append(Edge(y_min, y_max, x_min, slope))

    edges.sort(key=lambda e: (e.y_min, e.x_min))
    return edges


def fill_polygon(polygon, width, height):
    if not polygon:
        return [[0 for _ in range(width)] for _ in range(height)]

    y_min = int(min(p.y for p in polygon))
    y_max = int(max(p.y for p in polygon))

    y_min = max(0, y_min)
    y_max = min(height - 1, y_max)

    edges = build_edge_table(polygon)
    if not edges:
        return [[0 for _ in range(width)] for _ in range(height)]

    raster = [[0 for _ in range(width)] for _ in range(height)]

    active_edges = []
    edge_index = 0

    for y in range(y_min, y_max + 1):
        while edge_index < len(edges) and int(edges[edge_index].y_min) <= y:
            active_edges.append(edges[edge_index])
            edge_index += 1

        active_edges = [e for e in active_edges if int(e.y_max) > y]

        active_edges.sort(key=lambda e: e.x_min)

        for i in range(0, len(active_edges), 2):
            if i + 1 < len(active_edges):
                x_start = int(math.ceil(active_edges[i].x_min))
                x_end = int(math.ceil(active_edges[i + 1].x_min))

                x_start = max(0, x_start)
                x_end = min(width, x_end)

                for x in range(x_start, x_end):
                    if 0 <= x < width and 0 <= y < height:
                        raster[y][x] = 1

        for edge in active_edges:
            edge.x_min += edge.slope

    return raster


def save_pbm(filename, raster):
    height = len(raster)
    width = len(raster[0]) if height > 0 else 0

    with open(filename, 'w') as f:
        f.write("P1\n")
        f.write(f"{width} {height}\n")

        for y in range(height - 1, -1, -1): 
            row = ' '.join(str(raster[y][x]) for x in range(width))
            f.write(row + '\n')


def main():
    subject_polygon = [
        Point(100, 100),
        Point(300, 150),
        Point(250, 300),
        Point(150, 250),
        Point(50, 200)
    ]

    clip_polygon = [
        Point(80, 80),
        Point(350, 80),
        Point(350, 350),
        Point(80, 350)
    ]

    result_polygon = sutherland_hodgman(subject_polygon, clip_polygon)

    print("Subject Polygon:", subject_polygon)
    print("Clip Window:", clip_polygon)
    print("Clipped Result:", result_polygon)

    width, height = 400, 400
    raster = fill_polygon(result_polygon, width, height)

    save_pbm("output.pbm", raster)
    print("Result saved to file output.pbm")

    try:
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches

        fig, ax = plt.subplots(figsize=(8, 8))

        raster_array = [[raster[y][x] for x in range(width)] for y in range(height)]
        ax.imshow(raster_array, cmap='gray', origin='lower', extent=[0, width, 0, height])

        subject_x = [p.x for p in subject_polygon] + [subject_polygon[0].x]
        subject_y = [p.y for p in subject_polygon] + [subject_polygon[0].y]
        ax.plot(subject_x, subject_y, 'r-', linewidth=2, alpha=0.5, label='Subject Polygon (Original)')

        clip_x = [p.x for p in clip_polygon] + [clip_polygon[0].x]
        clip_y = [p.y for p in clip_polygon] + [clip_polygon[0].y]
        ax.plot(clip_x, clip_y, 'b--', linewidth=2, label='Clip Window')

        if result_polygon:
            result_x = [p.x for p in result_polygon] + [result_polygon[0].x]
            result_y = [p.y for p in result_polygon] + [result_polygon[0].y]
            ax.plot(result_x, result_y, 'g-', linewidth=3, label='Clipped Result')

        ax.set_xlim(0, width)
        ax.set_ylim(0, height)
        ax.set_aspect('equal')
        ax.legend()
        ax.set_title('Polygon Clipping and Filling')
        ax.grid(True, alpha=0.3)
        ax.set_xlabel('X')
        ax.set_ylabel('Y')

        plt.savefig('visualization.png', dpi=150)
        plt.show()

    except ImportError:
        print("To enable visualization, please install matplotlib: pip install matplotlib")

if __name__ == "__main__":
    main()