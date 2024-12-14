from fractions import Fraction
from warnings import warn
import re

class Simplex(object):
    def __init__(self, num_vars, constraints, objective_function, skip_phase1=False):
        self.num_vars = num_vars
        self.constraints = constraints
        self.objective = objective_function[0]
        self.objective_function = objective_function[1]
        self.coeff_matrix, self.r_rows, self.num_s_vars, self.num_r_vars = self.construct_matrix_from_constraints()
        del self.constraints
        self.basic_vars = [0 for i in range(len(self.coeff_matrix))]

        if not skip_phase1:
            self.phase1()
            r_index = self.num_r_vars + self.num_s_vars

            for i in self.basic_vars:
                if i > r_index:
                    raise ValueError("Infeasible solution")

            self.delete_r_vars()

        if 'min' in self.objective.lower():
            self.solution = self.objective_minimize()
        else:
            self.solution = self.objective_maximize()
        self.optimize_val = self.coeff_matrix[0][-1]

    def construct_matrix_from_constraints(self):
        num_s_vars = 0
        num_r_vars = 0
        for expression in self.constraints:
            if '>=' in expression:
                num_s_vars += 1
            elif '<=' in expression:
                num_s_vars += 1
                num_r_vars += 1
            elif '=' in expression:
                num_r_vars += 1
        total_vars = self.num_vars + num_s_vars + num_r_vars

        coeff_matrix = [[Fraction("0/1") for i in range(total_vars + 1)] for j in range(len(self.constraints) + 1)]
        s_index = self.num_vars
        r_index = self.num_vars + num_s_vars
        r_rows = []
        for i in range(1, len(self.constraints) + 1):
            constraint = self.constraints[i - 1].split(' ')

            for j in range(len(constraint)):
                if '_' in constraint[j]:
                    coeff, index = constraint[j].split('_')
                    coeff = re.sub(r'[^\d./-]', '', coeff)
                    if constraint[j - 1] == '-':
                        coeff_matrix[i][int(index) - 1] = Fraction("-" + coeff[:-1] + "/1")
                    else:
                        coeff_matrix[i][int(index) - 1] = Fraction(coeff)

                elif constraint[j] == '<=':
                    coeff_matrix[i][s_index] = Fraction("1/1")
                    s_index += 1

                elif constraint[j] == '>=':
                    coeff_matrix[i][s_index] = Fraction("-1/1")
                    coeff_matrix[i][r_index] = Fraction("1/1")
                    s_index += 1
                    r_index += 1
                    r_rows.append(i)

                elif constraint[j] == '=':
                    coeff_matrix[i][r_index] = Fraction("1/1")
                    r_index += 1
                    r_rows.append(i)

            try:
                rhs = float(constraint[-1])
                coeff_matrix[i][-1] = Fraction(rhs).limit_denominator()  # Converta para Fraction
            except ValueError:
                raise ValueError(f"Invalid right-hand side value: {constraint[-1]}")

        return coeff_matrix, r_rows, num_s_vars, num_r_vars

    def print_iteration_table(self, iteration):
        print(f"\nIteration {iteration}:\n")
        header = ['Basic Vars'] + [f'x_{i + 1}' for i in range(self.num_vars)] + \
                 [f'S_{i + 1}' for i in range(self.num_s_vars)] + \
                 [f'R_{i + 1}' for i in range(self.num_r_vars)] + ['b']
        print(header)

        for i, row in enumerate(self.coeff_matrix):
            row_label = f'R_{i}' if i > 0 else 'Z'
            print([row_label] + [float(value) for value in row])

    def phase1(self):
        r_index = self.num_vars + self.num_s_vars
        for i in range(r_index, len(self.coeff_matrix[0]) - 1):
            self.coeff_matrix[0][i] = Fraction("-1/1")
        coeff_0 = 0
        for i in self.r_rows:
            self.coeff_matrix[0] = add_row(self.coeff_matrix[0], self.coeff_matrix[i])
            self.basic_vars[i] = r_index
            r_index += 1
        s_index = self.num_vars
        for i in range(1, len(self.basic_vars)):
            if self.basic_vars[i] == 0:
                self.basic_vars[i] = s_index
                s_index += 1

        iteration = 1
        self.print_iteration_table(iteration)

        key_column = max_index(self.coeff_matrix[0])
        condition = self.coeff_matrix[0][key_column] > 0

        while condition:
            key_row = self.find_key_row(key_column=key_column)
            self.basic_vars[key_row] = key_column
            pivot = self.coeff_matrix[key_row][key_column]
            self.normalize_to_pivot(key_row, pivot)
            self.make_key_column_zero(key_column, key_row)

            iteration += 1
            self.print_iteration_table(iteration)

            key_column = max_index(self.coeff_matrix[0])
            condition = self.coeff_matrix[0][key_column] > 0

    def find_key_row(self, key_column):
        min_val = float("inf")
        min_i = 0
        for i in range(1, len(self.coeff_matrix)):
            if self.coeff_matrix[i][key_column] > 0:
                val = self.coeff_matrix[i][-1] / self.coeff_matrix[i][key_column]
                if val < min_val:
                    min_val = val
                    min_i = i
        if min_val == float("inf"):
            raise ValueError("Unbounded solution")
        if min_val == 0:
            warn("Dengeneracy")
        return min_i

    def normalize_to_pivot(self, key_row, pivot):
        for i in range(len(self.coeff_matrix[0])):
            self.coeff_matrix[key_row][i] /= pivot

    def make_key_column_zero(self, key_column, key_row):
        num_columns = len(self.coeff_matrix[0])
        for i in range(len(self.coeff_matrix)):
            if i != key_row:
                factor = self.coeff_matrix[i][key_column]
                for j in range(num_columns):
                    self.coeff_matrix[i][j] -= self.coeff_matrix[key_row][j] * factor

    def delete_r_vars(self):
        for i in range(len(self.coeff_matrix)):
            non_r_length = self.num_vars + self.num_s_vars + 1
            length = len(self.coeff_matrix[i])
            while length != non_r_length:
                del self.coeff_matrix[i][non_r_length - 1]
                length -= 1

    def update_objective_function(self):
        objective_function_coeffs = self.objective_function.split()
        for i in range(len(objective_function_coeffs)):
            if '_' in objective_function_coeffs[i]:
                coeff, index = objective_function_coeffs[i].split('_')
                if objective_function_coeffs[i - 1] == '-':
                    self.coeff_matrix[0][int(index) - 1] = Fraction(coeff[:-1] + "/1")
                else:
                    self.coeff_matrix[0][int(index) - 1] = Fraction("-" + coeff[:-1] + "/1")

    def check_alternate_solution(self):
        for i in range(len(self.coeff_matrix[0])):
            if self.coeff_matrix[0][i] and i not in self.basic_vars[1:]:
                warn("Alternate Solution exists")
                break

    def objective_minimize(self):
        self.update_objective_function()

        for row, column in enumerate(self.basic_vars[1:]):
            if self.coeff_matrix[0][column] != 0:
                self.coeff_matrix[0] = add_row(self.coeff_matrix[0], multiply_const_row(-self.coeff_matrix[0][column], self.coeff_matrix[row + 1]))

        iteration = 1
        self.print_iteration_table(iteration)

        key_column = max_index(self.coeff_matrix[0])
        condition = self.coeff_matrix[0][key_column] > 0

        while condition:
            key_row = self.find_key_row(key_column=key_column)
            self.basic_vars[key_row] = key_column
            pivot = self.coeff_matrix[key_row][key_column]
            self.normalize_to_pivot(key_row, pivot)
            self.make_key_column_zero(key_column, key_row)

            iteration += 1
            self.print_iteration_table(iteration)

            key_column = max_index(self.coeff_matrix[0])
            condition = self.coeff_matrix[0][key_column] > 0

        solution = {}
        for i, var in enumerate(self.basic_vars[1:]):
            if var < self.num_vars:
                solution['x_' + str(var + 1)] = self.coeff_matrix[i + 1][-1]

        for i in range(0, self.num_vars):
            if i not in self.basic_vars[1:]:
                solution['x_' + str(i + 1)] = Fraction("0/1")
        self.check_alternate_solution()
        return solution

    def objective_maximize(self):
        self.update_objective_function()

        for row, column in enumerate(self.basic_vars[1:]):
            if self.coeff_matrix[0][column] != 0:
                self.coeff_matrix[0] = add_row(self.coeff_matrix[0], multiply_const_row(-self.coeff_matrix[0][column], self.coeff_matrix[row + 1]))

        iteration = 1
        self.print_iteration_table(iteration)

        key_column = min_index(self.coeff_matrix[0])
        condition = self.coeff_matrix[0][key_column] < 0

        while condition:
            key_row = self.find_key_row(key_column=key_column)
            self.basic_vars[key_row] = key_column
            pivot = self.coeff_matrix[key_row][key_column]
            self.normalize_to_pivot(key_row, pivot)
            self.make_key_column_zero(key_column, key_row)

            iteration += 1
            self.print_iteration_table(iteration)

            key_column = min_index(self.coeff_matrix[0])
            condition = self.coeff_matrix[0][key_column] < 0

        solution = {}
        for i, var in enumerate(self.basic_vars[1:]):
            if var < self.num_vars:
                solution['x_' + str(var + 1)] = self.coeff_matrix[i + 1][-1]

        for i in range(0, self.num_vars):
            if i not in self.basic_vars[1:]:
                solution['x_' + str(i + 1)] = Fraction("0/1")
        self.check_alternate_solution()
        return solution

def add_row(row1, row2):
    return [i + j for i, j in zip(row1, row2)]

def multiply_const_row(const, row):
    return [i * const for i in row]

def max_index(row):
    max_i = 0
    for i in range(1, len(row) - 1):
        if row[i] > row[max_i]:
            max_i = i
    return max_i

def min_index(row):
    min_i = 0
    for i in range(1, len(row) - 1):
        if row[i] < row[min_i]:
            min_i = i
    return min_i