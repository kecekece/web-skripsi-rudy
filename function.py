def load_keys(filepath):
    keys = {}
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "=" in line:
                key, value = line.split("=", 1)
                # hapus tanda petik satu
                value = value.strip().strip("'")
                keys[key.strip()] = value
    return keys


def get_key(key_name):
    keys = load_keys("key.txt")
    return keys.get(key_name)

# print(get_key("consumer_key"))