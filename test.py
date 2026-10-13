map = {
    'a': 1,
    'b': 2,
}

def f(**kwargs):
    print(kwargs)
    print(*kwargs)

print(map)
print(*map)
f(**map)