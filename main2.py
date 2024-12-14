from simplex import Simplex

objective = ('maximize', '1x_1 + 2x_2 + 3x_3 + 4x_4')
constraints = ['0x_1 + 2x_2 + 3x_3 + 0x_4 <= 10', '1x_1 + 0x_2 + 0x_3 + 4x_4 <= 20.4']
Lp_system = Simplex(num_vars=4, constraints=constraints, objective_function=objective, skip_phase1=True)
print(Lp_system.solution)
print(Lp_system.optimize_val)