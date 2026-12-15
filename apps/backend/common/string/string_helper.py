def to_lowercase(value):
    uppercase = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    lowercase = "abcdefghijklmnopqrstuvwxyz"
 
    result = ""
 
    for char in value:
        if char in uppercase:
            index = uppercase.index(char)
            result += lowercase[index]
        else:
            result += char
 
    return result