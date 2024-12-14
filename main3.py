from simplex import Simplex

objective = ('maximize', '1x_1 + 1.2x_2 + 1.5x_3')
constraints = ['4x_1 + 1x_2 + 0.8x_3 <= 10', '0.9x_1 + 1x_2 + 5x_3 <= 9.5', '1.2x_1 + 3x_2 + 1.5x_3 <= 11']
Lp_system = Simplex(num_vars=3, constraints=constraints, objective_function=objective)
print(Lp_system.solution)
print(Lp_system.optimize_val)