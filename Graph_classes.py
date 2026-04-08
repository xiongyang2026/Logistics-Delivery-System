import csv
import my_heapq
import tkinter as tk
from tkinter import ttk

# ================= Align coordinates =================
LON_MIN = 73.0   
LON_MAX = 135.5  
LAT_MIN = 18.0   
LAT_MAX = 54.0   
# =====================================================

class Graph:
    def __init__(self, name, longitude, latitude):
        self.name = name
        self.longitude = longitude
        self.latitude = latitude
        self.neighbors = {}

    def add_neighbors(self, neighbor_node, distance):
        if isinstance(neighbor_node, Graph):
            self.neighbors[neighbor_node.name] = distance
            neighbor_node.neighbors[self.name] = distance

    def shortest_path(self, start_node, end_node, all_nodes):
        if start_node.name == end_node.name: return [], 0
        dist_dict = {node.name: float('inf') for node in all_nodes.values()}
        dist_dict[start_node.name] = 0
        prev_nodes = {}
        pq = [(0, start_node.name)]
        while pq:
            curr_d, curr_n = my_heapq.heappop(pq)
            if curr_d > dist_dict[curr_n]: continue
            for neighbor, weight in all_nodes[curr_n].neighbors.items():
                d = curr_d + weight
                if d < dist_dict[neighbor]:
                    dist_dict[neighbor] = d
                    prev_nodes[neighbor] = curr_n
                    my_heapq.heappush(pq, (d, neighbor))
        path = []
        curr = end_node.name
        while curr in prev_nodes:
            path.append(curr)
            curr = prev_nodes[curr]
        if path: path.append(start_node.name); path.reverse()
        return [all_nodes[n] for n in path], dist_dict[end_node.name]
    
def cost_calculator(distance,fuel_consumption_l_per100km=35,fuel_price_per_liter=8.4,ave_speed_kmh=80,time_cost_per_h=60):
    total_fuel_cost = distance * (fuel_consumption_l_per100km/100.0)  * fuel_price_per_liter
    total_time_cost = (distance/ave_speed_kmh) * time_cost_per_h

    return{"total_fuel_cost":total_fuel_cost,"total_time_cost":total_time_cost}

class PathFinderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("logiststics delivery system")
        self.root.geometry("1300x820")
        
        self.nodes = self.load_data()
        self.city_list = sorted(list(self.nodes.keys()))

        
        left = ttk.Frame(root, padding="15", width=300)
        left.pack(side=tk.LEFT, fill=tk.Y)
        right = ttk.Frame(root, padding="10")
        right.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)

        ttk.Label(left, text="Path planning", font=("微软雅黑", 12, "bold")).pack(pady=10)
        
        ttk.Label(left, text="START:").pack(anchor="w")
        self.s_box = ttk.Combobox(left, values=self.city_list, state="readonly", font=("微软雅黑", 9))
        self.s_box.pack(fill=tk.X, pady=5)

        ttk.Label(left, text="END:").pack(anchor="w")
        self.e_box = ttk.Combobox(left, values=self.city_list, state="readonly", font=("微软雅黑", 9))
        self.e_box.pack(fill=tk.X, pady=5)

        ttk.Button(left, text="Generate the optimal path", command=self.draw).pack(pady=15)

        self.txt = tk.Text(left, height=25, width=38, state="disabled", bg="#fcfcfc", font=("微软雅黑", 9), relief=tk.FLAT)
        self.txt.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(right, bg="white", bd=0, highlightthickness=0)
        self.canvas.pack(expand=True, fill=tk.BOTH)
        
        try:
            self.bg_img = tk.PhotoImage(file="china_map.png")
            self.cw, self.ch = self.bg_img.width(), self.bg_img.height()
            self.canvas.config(width=self.cw, height=self.ch)
            self.canvas.create_image(self.cw//2, self.ch//2, image=self.bg_img)
        except:
            self.cw, self.ch = 900, 700
            self.canvas.config(width=self.cw, height=self.ch)

        self.draw_all_provinces()

    def load_data(self):
        nodes = {}
        try:
            with open("Nodes_save/Code_1.csv", 'r', encoding='utf-8') as f:
                for r in csv.DictReader(f):
                    nodes[r['name']] = Graph(r['name'], float(r['longitude']), float(r['latitude']))
            with open("Nodes_save/Code_2.csv", 'r', encoding='utf-8') as f:
                for r in csv.DictReader(f):
                    if r['source'] in nodes and r['target'] in nodes:
                        nodes[r['source']].add_neighbors(nodes[r['target']], float(r['distance_km']))
        except: pass
        return nodes

    def to_xy(self, lon, lat):
        x = (lon - LON_MIN) / (LON_MAX - LON_MIN) * self.cw
        y = self.ch - (lat - LAT_MIN) / (LAT_MAX - LAT_MIN) * self.ch
        return x, y

    def draw_all_provinces(self):
        
        for n in self.nodes.values():
            x, y = self.to_xy(n.longitude, n.latitude)
            # basic points in the graph
            self.canvas.create_oval(x-2, y-2, x+2, y+2, fill="white", outline="#95a5a6", tags="base")
            # name: 6.5 font
            self.canvas.create_text(x, y+7, text=n.name, fill="#7f8c8d", font=("微软雅黑", 7), tags="base")

    def draw(self):
        s_n, e_n = self.s_box.get(), self.e_box.get()
        if not s_n or not e_n: return

        self.canvas.delete("path_layer")
        path, d = self.nodes[s_n].shortest_path(self.nodes[s_n], self.nodes[e_n], self.nodes)
        
        self.txt.config(state="normal"); self.txt.delete(1.0, tk.END)
        if path:
            self.txt.insert(tk.END, f"The total distance: {d:.2f} km\n" + " -> ".join([n.name for n in path]))     
        
            # 1. path line
            for i in range(len(path)-1):
                x1, y1 = self.to_xy(path[i].longitude, path[i].latitude)
                x2, y2 = self.to_xy(path[i+1].longitude, path[i+1].latitude)
                self.canvas.create_line(x1, y1, x2, y2, fill="#e74c3c", width=1.5, capstyle=tk.ROUND, tags="path_layer")
            
            # 2. red color with the start point and end points
            for i, n in enumerate(path):
                x, y = self.to_xy(n.longitude, n.latitude)
                is_endpoint = (i == 0 or i == len(path)-1)
                
                
                r = 3 if is_endpoint else 1.5
                self.canvas.create_oval(x-r, y-r, x+r, y+r, fill="#c0392b", outline="white", tags="path_layer")
                # use red color to highlight the start point and end point
                if is_endpoint:
                    self.canvas.create_text(x, y-10, text=n.name, fill="#c0392b", font=("微软雅黑", 9, "bold"), tags="path_layer")
            cost_info = cost_calculator(distance=d)
            self.txt.insert(tk.END, "\n--- Cost Estimation ---\n")
            self.txt.insert(tk.END, f"Fuel Cost: ¥{cost_info['total_fuel_cost']}\n")
            self.txt.insert(tk.END, f"Time Cost: ¥{cost_info['total_time_cost']}\n")          
        self.txt.config(state="disabled")

if __name__ == "__main__":
    root = tk.Tk()
    app = PathFinderGUI(root)
    root.mainloop()





   
