import socket
import json
from price import convert_coin

HOST = 'localhost'
PORT = 5001

def start_server(host=HOST, port=PORT):
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.settimeout(1.0)
    
    server.bind((host, port))
    server.listen(1)

    print(f'-> [TCP SERVER] - Server initiated at {host}:{port}')
    print('Waiting for connections...')
    print('Press Ctrl+C to stop the server')

    server_started = True

    try:
        while server_started:
            
            try:
                print('\n[WAITING] Waiting for client to connect...')
                connection, address = server.accept()
                print(f'-> [TCP SERVER] - Client connected {address[0]}:{address[1]}')
                
                connection.settimeout(None)

                try:
                    while True:
                        # Recebe dados do cliente
                        data = connection.recv(1024)

                        if not data:
                            print(f'\t[CLIENT DISCONNECTED] - Client {address[0]}:{address[1]} has been disconnected')
                            break

                        message = data.decode('utf-8').strip()
                        print(f'\n[{address[0]}:{address[1]}] Request: {message}')

                        # Verifica comando de shutdown
                        if message.upper() == 'BEIJINHOS':
                            response = {
                                'success': True, 
                                'type': 'shutdown', 
                                'message': 'Hora do sonhinho!'
                            }
                            connection.send(json.dumps(response).encode('utf-8'))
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
                        connection.send(json.dumps(response).encode('utf-8'))

                except ConnectionResetError:
                    print(f'[ERROR] Connection reset by client {address[0]}:{address[1]}')
                except BrokenPipeError:
                    print(f'[ERROR] Broken pipe - Client {address[0]}:{address[1]} disconnected unexpectedly')
                except Exception as e:
                    print(f'[ERROR] Error with client {address[0]}:{address[1]}: {e}')
                finally:
                    connection.close()
                    print(f'[CLOSED] Connection with {address[0]}:{address[1]} closed\n')
            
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
        print('TCP Server finalized.\n')

if __name__ == '__main__':
    start_server()