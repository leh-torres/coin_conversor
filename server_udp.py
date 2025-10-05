import socket
import json
from price import convert_coin

HOST = 'localhost'
PORT = 5000

def start_server(host=HOST, port=PORT):
    
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((host, port))
    server.settimeout(1.0)

    print(f'-> [UDP SERVER] - Server initiated at {host}:{port}')
    print('Waiting for requests...')
    print('Press Ctrl+C to stop the server')

    server_started = True

    try:
        while server_started:
            
            try:
                # Recebe dados do cliente
                data, client_address = server.recvfrom(1024)
                message = data.decode('utf-8').strip()
                print(f'\n[{client_address[0]}:{client_address[1]}] Request: {message}')

                # Verifica comando de shutdown
                if message.upper() == 'BEIJINHOS':
                    response = {
                        'success': True, 
                        'type': 'shutdown', 
                        'message': 'Hora do sonhinho!'
                    }
                    server.sendto(json.dumps(response).encode('utf-8'), client_address)
                    print(f'\n[SHUTDOWN] Shutdown command received')
                    server_started = False
                    break

                # Processa requisição de conversão
                try:
                    message_parts = message.split()
                    value = float(message_parts[0])
                    coin = message_parts[1].upper()

                    converted_value, quote = convert_coin(value, coin)
                    
                    if converted_value is not None:
                        response = {
                            'success': True,
                            'type': 'convertion',
                            'value': converted_value,
                            'original_value': value,
                            'current_quote': quote,
                            'coin': coin
                        }
                        print(f'[RESPONSE] {value:.2f} {coin} → R$ {converted_value:.2f} (quote: {quote:.4f})')
                    else:
                        response = {
                            'success': False,
                            'type': 'error',
                            'error': f'Invalid coin: {coin}'
                        }
                        print(f'[ERROR] Invalid coin: {coin}')

                except (IndexError, ValueError) as e:
                    response = {
                        'success': False,
                        'type': 'error',
                        'error': 'Invalid format. Use: value coin (ex: 100 USD)'
                    }
                    print(f'[ERROR] Invalid format: {e}')
                except Exception as e:
                    response = {
                        'success': False,
                        'type': 'error',
                        'error': f'Processing error: {str(e)}'
                    }
                    print(f'[ERROR] Processing error: {e}')

                # Envia resposta
                response_json = json.dumps(response)
                server.sendto(response_json.encode('utf-8'), client_address)

            except socket.timeout:
                continue

    except KeyboardInterrupt:
        print('\n\n[SHUTDOWN] Server stopped by user (Ctrl+C)')
    except OSError as e:
        print(f'\n[ERROR] Socket error: {e}')
        print('Tip: Port may be in use. Wait a few seconds or change the port.')
    except Exception as e:
        print(f'\n[ERROR] Server error: {e}')
    finally:
        server.close()
        print('UDP Server finalized.\n')

if __name__ == '__main__':
    start_server()