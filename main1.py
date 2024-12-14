from simplex import Simplex

objective = ('maximize', '2x_1 + 4x_2 + 5x_3 + 3x_4')
constraints = ['3.1x_1 + 0.3x_2 + 0.5x_3 + 0.4x_4 <= 40', '0.4x_1 + 0.3x_2 + 0.2x_3 + 0.4x_4 <= 40','0.3x_1 + 0.4x_2 + 0.3x_3 + 0.2x_4 <= 60']
Lp_system = Simplex(num_vars=4, constraints=constraints, objective_function=objective, skip_phase1=True)
print(Lp_system.solution)
print(Lp_system.optimize_val)