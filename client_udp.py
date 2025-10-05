import socket
import json

HOST = 'localhost'
PORT = 5000

def start_client(host=HOST, port=PORT):
    """Inicia o cliente UDP para conversão de moedas"""
    
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(10.0)

    print(f'-> [UDP CLIENT] Connected to server {host}:{port}')
    print(' ====== Currency convertor ======')
    print(' * Available Coins: USD - EUR - ARS - CNY')
    print(' * Expected format: 100 USD')
    print(' * Type BEIJINHOS to SHUTDOWN the server.')
    print(' ================================')

    try:
        while True:
            
            message = input('\n-> Enter value and coin: ').strip()
            
            if not message: 
                continue

            # Envia mensagem para o servidor
            try:
                client.sendto(message.encode('utf-8'), (host, port))
                print('Waiting for server response...')
                
            except Exception as e:
                print(f"\n[ERROR]: Could not send message: {e}")
                break

            # Recebe resposta do servidor
            try:
                response, _ = client.recvfrom(1024)
                response_json = response.decode('utf-8')

                if not response_json:
                    print("\n[ERROR]: Server closed connection")
                    break

                data = json.loads(response_json)

                # Processa resposta baseada no tipo
                response_type = data.get('type', 'convertion')

                print()  

                if response_type == 'convertion' and data['success']:
                    print("[CONVERSION COMPLETED]")
                    print(f"  {data['original_value']:.2f} {data['coin']} = R$ {data['value']:.2f}")
                    print(f"  Current quote: R$ {data['current_quote']:.4f}")

                elif response_type == 'shutdown':
                    print(f"{data.get('message', 'Server is shutting down')}")
                    print("\nServer is shutting down...")
                    break
                    
                elif response_type == 'error' or not data['success']:
                    print("[ERROR]")
                    print(f"  {data.get('error', 'Unknown error')}")
                
                else:
                    print(f"Unexpected response: {data}")

            except socket.timeout:
                print("\n[ERROR]: Timeout. Server didn't respond.")
            except json.JSONDecodeError:
                print("\n[ERROR]: Invalid JSON response from server")
            except Exception as e:
                print(f"\n[ERROR]: Could not receive response: {e}")
                break

    except KeyboardInterrupt:
        print("\n\n[INFO]: Client interrupted by user (Ctrl+C)")
    except Exception as e:
        print(f"\n[ERROR]: {e}")
    finally:
        client.close()
        print("\n[UDP CLIENT FINALIZED]\n")

if __name__ == "__main__":
    start_client()