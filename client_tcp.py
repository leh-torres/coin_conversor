import socket
import json

HOST = 'localhost'
PORT = 5001

def start_client(host=HOST, port=PORT):
    """Inicia o cliente TCP para conversão de moedas"""
    
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        print('Connecting to server...')
        client.connect((host, port))

        print(f'-> [TCP CLIENT] Successful connection to server {host}:{port}')
        print(' ====== Currency convertor ======')
        print(' * Available Coins: USD - EUR - ARS - CNY')
        print(' * Expected format: 100 USD')
        print(' * Type BEIJINHOS to SHUTDOWN the server.')
        print(' ================================')

        while True:
            
            message = input('\n-> Enter value and coin: ').strip()
            
            if not message: 
                continue

            # Envia mensagem para o servidor
            try:
                client.send(message.encode('utf-8'))

            except BrokenPipeError:
                print("\n[ERROR]: Connection lost with server")
                break
            except Exception as e:
                print(f"\n[ERROR]: Could not send message: {e}")
                break

            # Recebe resposta do servidor
            try:
                response_json = client.recv(1024).decode('utf-8')

                if not response_json:
                    print("\n[ERROR]: Server closed connection")
                    break

                data = json.loads(response_json)

                # Processa resposta baseada no tipo
                response_type = data.get('type', 'unknown')

                print()  

                if response_type == 'convertion' and data['success']:
                    print("[CONVERSION COMPLETED]")
                    print(f"  {data['original_value']:.2f} {data['coin']} = R$ {data['value']:.2f}")
                    print(f"  Current quote: R$ {data['current_quote']:.4f}")

                elif response_type == 'disconnected':
                    print(f"{data['message']}")
                    print("\nClosing connection...")
                    break
                
                elif response_type == 'shutdown':
                    print(f"{data['message']}")
                    print("\nServer is shutting down...")
                    break
                    
                elif response_type == 'error' or not data['success']:
                    print("[ERROR]")
                    print(f"  {data.get('error', 'Unknown error')}")
                
                else:
                    print(f"Unexpected response: {data}")
                
            except ConnectionResetError:
                print("\n[ERROR]: Connection reset by server")
                break
            except json.JSONDecodeError:
                print("\n[ERROR]: Invalid JSON response from server")
                break
            except Exception as e:
                print(f"\n[ERROR]: Could not receive response: {e}")
                break

    except ConnectionRefusedError:
        print(f"\n[ERROR]: Could not connect to server {host}:{port}")
        print("Make sure the server is running.")
    except KeyboardInterrupt:
        print("\n\n[INFO]: Client interrupted by user (Ctrl+C)")
    except Exception as e:
        print(f"\n[ERROR]: {e}")
    finally:
        client.close()
        print("\n[TCP CLIENT FINALIZED]\n")

if __name__ == "__main__":
    start_client()