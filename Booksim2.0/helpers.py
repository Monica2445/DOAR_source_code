# Import python libraries
import math
import json
import copy

# Write a JSON file
def write_file(filename, content):
    file = open(filename, "w")
    file.write(json.dumps(content, indent=4))
    file.close()

# Read a JSON file
def read_file(filename):
    file = open(filename, "r")
    file_content = json.loads(file.read())
    file.close()
    return file_content