import gurobipy as gp
from gurobipy import GRB,quicksum
import numpy as np

# Sets
i_set = 3 # Suppliers
j_set = 3  # Warehouses
k_set = 3 # Railway stations
l_set = 3  # Distribution centers

# Random parameters
P_d = np.random.randint(1, 2, size=(i_set , j_set))
P_e = np.random.randint(1, 3, size=( i_set , k_set))
P_f = np.random.randint(1, 2, size=( j_set , k_set))
P_g = np.random.randint(1, 4, size=( k_set , l_set))

P_h = np.random.randint(10, 15, size=(i_set))
P_a = np.random.randint(20, 25, size=( i_set))
P_b = np.random.randint(15, 20,size=(j_set))
P_c = np.random.randint(15, 20,size= (k_set))


# Environmental parameters
d_pr = np.random.randint(1, 5, size=( i_set , j_set))
d_pp = np.random.randint(1, 5, size=( i_set , k_set))
d_rp = np.random.randint(1, 5, size=( j_set , k_set))
d_pd = np.random.randint(1, 5, size=(k_set ,l_set))

# Model
model = gp.Model('TransportationOptimization')

# Decision variables
x = model.addVars(i_set, j_set, name="x", lb=0)
y = model.addVars(i_set, k_set, name="y", lb=0)
z = model.addVars(j_set, k_set, name="z", lb=0)
w = model.addVars(k_set, l_set, name="w", lb=0)


# Objective functions (combined)

eco_obj = (quicksum(P_d[i, j] * x[i, j] for i in range(i_set) for j in range(j_set)) +
          quicksum(P_e[i, k] * y[i, k] for i in range(i_set) for k in range(k_set)) +
          quicksum(P_f[j, k] * z[j, k] for j in range(j_set) for k in range(k_set)) +
          quicksum(P_g[k, l] * w[k, l] for k in range(k_set) for l in range(l_set)))


env_obj = (quicksum(d_pr[i, j] * x[i, j] for i in range(i_set) for j in range(j_set)) +
          quicksum(d_pp[i, k] * y[i, k] for i in range(i_set) for k in range(k_set)) +
          quicksum(d_rp[j, k] * z[j, k] for j in range(j_set) for k in range(k_set)) +
          quicksum(d_pd[k, l] * w[k, l] for k in range(k_set) for l in range(l_set)))


model.setObjective(eco_obj, GRB.MINIMIZE)

# Constraints
# Minimum production capacity
model.addConstrs(quicksum(x[i, j] for j in range(j_set)) + quicksum(y[i, k] for k in range(k_set)) >= P_h[i] for i in range(i_set))

# Maximum production capacity

model.addConstrs(quicksum(x[i, j] for j in range(j_set)) + gp.quicksum(y[i, k] for k in range(k_set)) <= P_a[i] for i in range(i_set))

# Railway capacity

model.addConstrs(quicksum(x[i, j] for i in range(i_set)) <= P_b[j] for j in range (j_set))

# Balancing constraints

model.addConstrs(quicksum(z[j, k] for k in range(k_set))-quicksum(x[i, j] for i in range(i_set)) == 0 for j in range(j_set))

model.addConstrs(quicksum(w[k, l] for l in range(l_set)) == quicksum(y[i, k] for i in range(i_set)) + quicksum(z[j, k] for j in range(j_set)) for k in range (k_set))

# Railway capacity constraint

model.addConstrs(quicksum(y[i,k] for i in range(i_set)) + quicksum(z[j,k] for j in range (j_set)) >= P_c[k] for k in range (k_set))

model.addConstr(env_obj <= 200)

# Optimize
model.optimize()

# Display results
if model.status == GRB.OPTIMAL:
    print("Optimal solution found:")
    for i in range(i_set):
        for j in range(j_set):
            print(f"x[{i},{j}] = {x[i, j].x}")
    for i in range(i_set):
        for k in range(k_set):
            print(f"y[{i},{k}] = {y[i, k].x}")
    for j in range(j_set):
        for k in range(k_set):
            print(f"z[{j},{k}] = {z[j, k].x}")
    for k in range(k_set):
        for l in range(l_set):
            print(f"w[{k},{l}] = {w[k, l].x}")
else:
    print("No optimal solution found.")
