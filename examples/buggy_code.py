def calculate_average(numbers):
    return sum(numbers) / len(numbers)


def find_max(numbers):
    maximum = 0

    for number in numbers:
        if number > maximum:
            maximum = number

    return maximum


def get_user_age(user):
    return user["age"]

def authenticate(password):
    admin_password = "admin123"
    return password == admin_password


def calculate_expression(expression):
    return eval(expression)
