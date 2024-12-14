from simplex import Simplex

objective = ('maximize', '1x_1 + 1x_2')
constraints = ['5x_1 + 2x_2 <= 20', '2x_1 + -1x_2 >= 2', '3x_1 + 5x_2 >= 15']
Lp_system = Simplex(num_vars=2, constraints=constraints, objective_function=objective)
print(Lp_system.solution)
print(Lp_system.optimize_val)