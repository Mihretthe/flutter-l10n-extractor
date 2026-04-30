def capitalizeFirstLetter(word :str):
    if word:
        return word[0].upper() + word[1:]

def changePhraseToCamelCase(phrase: str):

    camelCase = phrase.split(" ")
    length = len(camelCase)

    for i in range(1, length):
        word = capitalizeFirstLetter(camelCase[i])
        camelCase[i] = word

    camelCase = "".join(camelCase)
    return camelCase

def replace(function, phrase):

    return function(changePhraseToCamelCase(phrase))

