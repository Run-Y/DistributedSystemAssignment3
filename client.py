import xmlrpc.client
from datetime import datetime
import socket

def main():
    proxy = xmlrpc.client.ServerProxy("http://localhost:8000/")

    while True:
        print("\n--- Distributed Notebook ---")
        print("1. Add Note")
        print("2. Get Notes by Topic")
        print("3. Search Wikipedia & Append")
        print("4. Exit")

        choice = input("Select an option: ")

        if choice == '4':
            break

        try:
            if choice == '1':
                topic = input("Enter topic: ")
                text = input("Enter note text: ")
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(proxy.add_note(topic, text, timestamp))

            elif choice == '2':
                topic = input("Enter topic to search: ")
                notes = proxy.get_notes(topic)
                if isinstance(notes, list):
                    for n in notes: print(n)
                else:
                    print(notes)

            elif choice == '3':
                topic = input("Enter term to lookup on Wikipedia: ")
                print(proxy.query_wikipedia(topic))

            else:
                print("Invalid choice.")

        except ConnectionRefusedError:
            print("\n[FAILURE] Connection Refused: The server is not running or the port is blocked.")
        except socket.timeout:
            print("\n[FAILURE] Timeout: The server is taking too long to respond.")
        except xmlrpc.client.Fault as err:
            print(f"\n[SERVER ERROR] A fault occurred: {err.faultString}")
        except Exception as e:
            print(f"\n[UNKNOWN ERROR] Something went wrong: {e}")


if __name__ == "__main__":
    main()