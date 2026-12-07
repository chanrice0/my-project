import time
import random
import math
from ortools.constraint_solver import routing_enums_pb2, pywrapcp  # type: ignore

def generate_instance(n_customers: int = 200):
    random.seed(42)
    coords = [(50, 50)] # 仓库在中间
    for _ in range(n_customers):
        coords.append((random.randint(0, 100), random.randint(0, 100)))
    
    demands = [0] + [random.randint(1, 5) for _ in range(n_customers)]
    
    matrix = [[0]*len(coords) for _ in range(len(coords))]
    for i in range(len(coords)):
        for j in range(len(coords)):
            if i != j:
                matrix[i][j] = round(math.dist(coords[i], coords[j]))
    return coords, demands, matrix

def build_model(coords, demands, matrix, num_vehicles=40, capacity=50):
    n = len(coords)
    manager = pywrapcp.RoutingIndexManager(n, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index, to_index):
        return matrix[manager.IndexToNode(from_index)][manager.IndexToNode(to_index)]
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    def demand_callback(from_index):
        return demands[manager.IndexToNode(from_index)]
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)

    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index, 0, [capacity] * num_vehicles, True, 'Capacity')
    
    return routing, manager

def run_config(coords, demands, matrix, num_vehicles, capacity, time_limit, strategy, metaheuristic):
    routing, _ = build_model(coords, demands, matrix, num_vehicles, capacity)
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = strategy
    search_parameters.local_search_metaheuristic = metaheuristic
    search_parameters.time_limit.FromSeconds(time_limit)

    start = time.perf_counter()
    solution = routing.SolveWithParameters(search_parameters)
    end = time.perf_counter()
    
    if solution:
        return int(solution.ObjectiveValue()), end - start
    return 0, 0.0