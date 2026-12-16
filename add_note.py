def add_note():
    """Add a note to the notes.txt file."""
    note = input("Enter your note: ")
    with open("notes.txt", "a") as f:
        f.write(note + "\n")
    print("Note added.")
note_tool = {
    "type": "function",
    "function": {
        "name": "add_note",
        "description": "Use this to add a note to the notes.txt file.",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    }
}