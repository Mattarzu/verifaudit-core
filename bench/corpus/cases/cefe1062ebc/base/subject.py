def balance(x):
    value = 0
    for debit in x:
        value = max(0, value-debit)
    return value
