import os

print("Current Folder:", os.getcwd())
print("Documents Folder Exists:", os.path.exists("documents"))
print("Files Inside Documents:", os.listdir("documents"))