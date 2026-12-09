def load_knowledge():
    with open("knowledge_base/troubleshooting.txt", "r", encoding="utf-8") as file:
        return file.read()


def find_troubleshooting_info(problem):
    knowledge = load_knowledge()

    sections = knowledge.split("\n\n")

    for section in sections:
        if problem.lower() in section.lower():
            return section

    return "No troubleshooting information found."



