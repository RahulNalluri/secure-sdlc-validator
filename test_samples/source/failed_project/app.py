import subprocess


password = "dummy-password-only"
api_key = "dummy-api-key-only"


def calculate(expression):
    return eval(expression)


def run_maintenance(command):
    return subprocess.run(command, shell=True, check=False)


if __name__ == "__main__":
    # TODO: remove unsafe demo behavior before deployment.
    print(calculate("2 + 2"))
    run_maintenance("echo maintenance")
    debug=True
