import os, uuid, json
from config import API_FILE, DEFAULT_LIMIT


def key_menu(secret, key):
    return [
        {
            "input": "1",
            "description": "show secret",
            "func": (print, (f"api: {secret}\n",))
        },
        {
            "input": "D",
            "description": "delete key",
            "func": (delete_key, (secret, key))
        },
        {
            "input": "0",
            "description": "back",
            "func": (lambda : 1, ())
        }
    ]


def select_key_menu():
    api_keys = load_api()
    options = []
    i = 1
    for secret in api_keys:
        key = api_keys[secret]
        title = f"""
----- KEY -----
name: {key["name"]}
limit: {key["limit"]}
api: [HIDDEN]
"""
        menu_args = (
                key_menu(str(secret), dict(key)),
                str(title),
                f'[key/{key["name"]}]> '
                )
        options.append(
                {
                    "input": str(i),
                    "description": key["name"],
                    "func": (menu, menu_args) 
                }
            )
        i += 1

    options.append(
            {
                "input": "0",
                "description": "back",
                "func": (lambda : 1, ())
            }
        )
    return options


def main_menu():
    return [
        {
            "input": "1",
            "description": "select key",
            "func": (menu, (select_key_menu(),"-----SELECT KEY-----", "[key]> "))
        },
        {
            "input": "2",
            "description": "create key",
            "func": (create_key, ())
        },
        {
            "input": "0",
            "description": "exit",
            "func": (exit, ())
        }
    ]


def load_api():
    if not os.path.exists(API_FILE): return {}
    with open(API_FILE, 'r') as f: return json.load(f)


def save_api(api_data):
    with open(API_FILE, 'w') as f: json.dump(api_data, f, indent=2)


def create_key():
    api_keys = load_api()
    names = map(lambda key: api_keys[key]["name"], api_keys)

    name = input("Keyname: ")
    if not name:
        print("Name cannot be empty!")
        return 0
    if name in names:
        print("Such a key already exists!")
        return 0

    try:
        limit = int(input(f"Limit in MB ({int(DEFAULT_LIMIT/1024/1024)} by default): ")) * 1024 * 1024 
    except:
        limit = DEFAULT_LIMIT
        print("[DEFAULT]")
    print(f"limit: {limit}B")

    secret = uuid.uuid4().hex

    api_keys[secret] = {
                "name" : name,
                "limit" : limit
            }
    save_api(api_keys)

    print("KEY CREATED")
    print(f"api secret: {secret}\n")
    return 2


def delete_key(secret, key):
    api_keys = load_api()
    api_keys.pop(secret)
    save_api(api_keys)
    print("KEY DELETED")
    print(f'name: {key["name"]}\n')
    return 3


def menu(options: list, title = "Menu", prompt = "> "):
    print(title)
    while True:
        for o in options:
            print(f'{o["input"]}. {o["description"]}')

        try:
            i = input(prompt)
        except KeyboardInterrupt:
            exit()
        except EOFError:
            print("^D")
            return

        correct = False
        for o in options:
            if i == o["input"]:
                correct = True
                back_count = o["func"][0](*o["func"][1])     # menu choice func
                if back_count: return back_count - 1
        
        if not correct:
            print("incorrect choice!")


def main():
    while True:
        menu(main_menu(), "-----API TOOL-----")


if __name__ == '__main__':
    main()
