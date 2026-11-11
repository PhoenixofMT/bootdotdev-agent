from functions.get_file_content import get_file_content

target = "lorem.txt"
result = get_file_content("calculator", target)
if len(result) < 100:
    print(result)
else:
    print(f"{target} length: {len(result)}")
    print(f"{target} truncated: {'truncated' in result}")

files = ["main.py",
         "pkg/calculator.py",
         "/bin/cat",
         "pkg/does_not_exist.py",
]

for file in files:
    print(get_file_content("calculator", file))
