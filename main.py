import sys
from src.agent import run 


if __name__ == "__main__":
    question = sys.argv[1]
    print(run(question))