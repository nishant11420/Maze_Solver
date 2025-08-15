import random
import heapq
import tkinter as tk

INF = float('inf')
CELL_SIZE = 25  # pixels

class Maze:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.grid = [['1' for _ in range(cols)] for _ in range(rows)]

    def generate_maze(self):
        random.seed()
        self.grid = [['1' for _ in range(self.cols)] for _ in range(self.rows)]
        self._carve_passage(0, 0)
        self.grid[0][0] = '0'                # Start
        self.grid[self.rows - 1][self.cols - 1] = '0'  # End

    def _carve_passage(self, r, c):
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        random.shuffle(directions)
        for dr, dc in directions:
            nr, nc = r + dr * 2, c + dc * 2
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid[nr][nc] == '1':
                self.grid[r + dr][c + dc] = '0'
                self.grid[nr][nc] = '0'
                self._carve_passage(nr, nc)

class Graph:
    def __init__(self, maze):
        self.rows = maze.rows
        self.cols = maze.cols
        self.adj_list = [[] for _ in range(self.rows * self.cols)]
        self.build_graph(maze)

    def index(self, r, c):
        return r * self.cols + c

    def build_graph(self, maze):
        for i in range(self.rows):
            for j in range(self.cols):
                if maze.grid[i][j] == '1':
                    continue
                neighbors = [(i-1,j),(i+1,j),(i,j-1),(i,j+1)]
                for ni,nj in neighbors:
                    if 0<=ni<self.rows and 0<=nj<self.cols and maze.grid[ni][nj]=='0':
                        self.adj_list[self.index(i,j)].append((self.index(ni,nj),1))

    def dijkstra_steps(self, start, end):
        dist = [INF]* (self.rows*self.cols)
        prev = [-1]* (self.rows*self.cols)
        dist[start] = 0
        pq = [(0,start)]
        visited_order = []

        while pq:
            current_dist, u = heapq.heappop(pq)
            if current_dist>dist[u]: continue
            visited_order.append(u)
            if u==end:
                break
            for v,w in self.adj_list[u]:
                if dist[u]+w<dist[v]:
                    dist[v]=dist[u]+w
                    prev[v]=u
                    heapq.heappush(pq,(dist[v],v))
        return visited_order, prev

def get_path(prev, target):
    path=[]
    at=target
    while at!=-1:
        path.append(at)
        at=prev[at]
    return list(reversed(path))

# ----------------- Tkinter GUI -----------------
class MazeApp:
    def __init__(self, rows=21, cols=21):
        self.rows, self.cols = rows, cols
        self.maze = Maze(rows, cols)
        self.root = tk.Tk()
        self.root.title("Interactive Maze Solver")
        self.canvas = tk.Canvas(self.root, width=cols*CELL_SIZE, height=rows*CELL_SIZE)
        self.canvas.pack()
        self.is_animating = False

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack()
        tk.Button(btn_frame, text="Generate Maze", command=self.generate_maze).pack(side='left')
        tk.Button(btn_frame, text="Solve Maze", command=self.solve_maze).pack(side='left')
        #self.start_stop_btn = tk.Button(btn_frame, text="Start/Stop", command=self.toggle_animation)
        #self.start_stop_btn.pack(side='left')
        tk.Button(btn_frame, text="Exit", command=self.root.destroy).pack(side='left')

        self.visited_order = []
        self.path_nodes = []

    def draw_maze(self, visited_nodes=set(), path_nodes=[]):
        self.canvas.delete("all")
        for r in range(self.rows):
            for c in range(self.cols):
                x1, y1 = c*CELL_SIZE, r*CELL_SIZE
                x2, y2 = x1+CELL_SIZE, y1+CELL_SIZE
                idx = r*self.cols + c
                if (r,c)==(0,0):
                    color="green"  # Start
                elif (r,c)==(self.rows-1,self.cols-1):
                    color="red"    # End
                elif idx in path_nodes:
                    color="green"  # Final path
                elif idx in visited_nodes:
                    color="yellow"  # Visited nodes
                elif self.maze.grid[r][c]=='1':
                    color="black"  # Wall
                else:
                    color="white"  # Open cell
                self.canvas.create_rectangle(x1,y1,x2,y2,fill=color,outline="gray")
        self.root.update()

    def generate_maze(self):
        self.is_animating=False
        self.maze.generate_maze()
        self.draw_maze()

    def solve_maze(self):
        self.is_animating=True
        graph = Graph(self.maze)
        start,end = 0, self.rows*self.cols-1
        self.visited_order, prev = graph.dijkstra_steps(start,end)
        self.path_nodes = get_path(prev,end)
        self.animate_solution()

    def animate_solution(self):
        visited_set = set()
        for idx in self.visited_order:
            if not self.is_animating:
                break
            visited_set.add(idx)
            self.draw_maze(visited_nodes=visited_set)
            self.root.after(30)
            self.root.update()
        # Show final path in green
        self.draw_maze(path_nodes=self.path_nodes)
        self.is_animating=False

    def toggle_animation(self):
        self.is_animating=not self.is_animating

    def run(self):
        self.generate_maze()
        self.root.mainloop()

if __name__=="__main__":
    app = MazeApp()
    app.run()
