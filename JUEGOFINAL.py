import random
import matplotlib.pyplot as plt

class Barco:
    """
    Clase que representa un barco en el juego de Batalla Naval.
    """
    def __init__(self, clase, dimension, id_barco, vivo=True):
        self.clase = clase
        self.dimension = dimension
        self.id = id_barco
        self.vivo = vivo

class Jugador:
    """
    Clase que representa a un jugador en el juego.
    """
    def __init__(self, nombre, apodo):
        self.nombre = nombre
        self.apodo = apodo
        self.puntos = 0
        self.bombas = 1
        self.misiles = 2
        self.barcos_restantes = 6
        
        # Inicializar barcos usando list comprehension
        tipos_barcos = [
            ("Portaviones", 5, 1),
            ("Buque de Guerra", 4, 2),
            ("Submarino", 3, 3),
            ("Submarino", 3, 4),
            ("Lancha Rapida", 2, 5),
            ("Lancha Rapida", 2, 6)
        ]
        self.barcos_disponibles = [Barco(clase, dim, id_b) for clase, dim, id_b in tipos_barcos]
        
        # Inicializar tableros usando list comprehension
        # tablero: 0=agua, positivo=barco vivo, negativo=barco impactado
        self.tablero = [[0 for _ in range(10)] for _ in range(10)]
        # tablero_ataque: 0=no disparado, 1=impacto, 2=fallo
        self.tablero_ataque = [[0 for _ in range(10)] for _ in range(10)]

class DisparoBase:
    """
    Clase base para los diferentes tipos de disparo.
    Contiene funcionalidades comunes a todos los tipos de disparo.
    """
    def __init__(self, juego):
        self.juego = juego
    
    def validar_coordenadas(self, x, y):
        """Verifica si las coordenadas están dentro del tablero 10x10."""
        return 0 <= x <= 9 and 0 <= y <= 9
    
    def obtener_jugadores(self, agresor, agredido):
        """
        Obtiene los objetos Jugador correspondientes a agresor y agredido.
        """
        jugador_agresor = self.juego.jugador1 if agresor == 1 else self.juego.jugador2
        jugador_agredido = self.juego.jugador1 if agredido == 1 else self.juego.jugador2
        return jugador_agresor, jugador_agredido
    
    def verificar_barco_hundido(self, jugador_agredido, id_barco):
        """
        Verifica si un barco ha sido completamente hundido.
        """
        # Usando list comprehension para verificar si quedan partes del barco
        quedan_partes = any(
            jugador_agredido.tablero[i][j] == id_barco 
            for i in range(10) for j in range(10)
        )
        
        # Si no quedan partes del barco vivas, marcarlo como hundido
        if not quedan_partes:
            for barco in jugador_agredido.barcos_disponibles:
                if barco.id == id_barco and barco.vivo:
                    barco.vivo = False
                    jugador_agredido.barcos_restantes -= 1
                    return True
        return False

class DisparoBala(DisparoBase):
    """
    Clase para disparos de bala común.
    Dispara a una sola casilla del tablero enemigo.
    """
    def disparar(self, x, y, agresor, agredido):
        """
        Realiza un disparo de bala en las coordenadas especificadas.
        """
        # Validar que las coordenadas estén dentro del tablero
        if not self.validar_coordenadas(x, y):
            return "No fue exitoso"
        
        jugador_agresor, jugador_agredido = self.obtener_jugadores(agresor, agredido)
        
        # Actualizar estadísticas globales de disparos
        if agresor == 1:
            self.juego.disparos_totales_j1 += 1
        else:
            self.juego.disparos_totales_j2 += 1
        
        # Obtener valor de la casilla objetivo
        v = jugador_agredido.tablero[y][x]
        
        if v > 0:
            # Impacto en barco - marcar como impactado
            jugador_agredido.tablero[y][x] = -v  # Valor negativo indica impacto
            jugador_agresor.tablero_ataque[y][x] = 1  # 1 = impacto registrado
            
            # Actualizar puntos y estadísticas
            jugador_agresor.puntos += 2
            if agresor == 1:
                self.juego.impactos_j1 += 1
            else:
                self.juego.impactos_j2 += 1
            
            # Verificar si se hundió el barco completo
            if self.verificar_barco_hundido(jugador_agredido, v):
                jugador_agresor.puntos += 2  # Bonus por hundir barco
                return "se ha impactado todo el barco, por tanto quedó eliminado!"
            
            return "Le diste!"
        
        elif v == 0:
            # Falló el disparo - agua
            jugador_agredido.tablero[y][x] = -1  # -1 = agua impactada
            jugador_agresor.tablero_ataque[y][x] = 2  # 2 = fallo registrado
            jugador_agresor.puntos -= 1  # Penalización por fallar
            return "No le diste a nada"
        
        else:
            # Ya se había disparado aquí anteriormente
            return "No fue exitoso"

class DisparoBomba(DisparoBase):
    """
    Clase para disparos de bomba.
    Dispara en un área 3x3 alrededor de las coordenadas especificadas.
    """
    def __init__(self, juego):
        super().__init__(juego)
    
    def disparar(self, x, y, agresor, agredido):
        """
        Realiza un disparo de bomba en el área 3x3 alrededor de (x,y).
        """
        jugador_agresor, jugador_agredido = self.obtener_jugadores(agresor, agredido)
        
        # Verificar disponibilidad de bombas
        if jugador_agresor.bombas <= 0:
            return "NO DISPONIBLE"
        
        # Verificar si parte del área de explosión cae fuera del tablero
        fuera_limites = any(
            not self.validar_coordenadas(x + dx, y + dy)
            for dx in [-1, 0, 1] for dy in [-1, 0, 1]
        )
        
        # Si cae fuera, pedir confirmación al jugador
        if fuera_limites:
            print("Aviso: Parte de la bomba caera fuera del mapa.")
            confirmacion = input("¿Desea continuar con el tiro? (S/N): ")
            if confirmacion.upper() == 'N':
                return "CANCELADO"
        
        # Consumir una bomba del inventario
        jugador_agresor.bombas -= 1
        
        # Actualizar estadísticas globales
        if agresor == 1:
            self.juego.disparos_totales_j1 += 1
        else:
            self.juego.disparos_totales_j2 += 1
        
        hubo_impacto = False
        hubo_hundido = False
        
        # Disparar en área 3x3 alrededor del punto central
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                xx, yy = x + dx, y + dy
                
                # Saltar coordenadas fuera del tablero
                if not self.validar_coordenadas(xx, yy):
                    continue
                
                v = jugador_agredido.tablero[yy][xx]
                
                if v > 0:
                    # Impacto en barco
                    hubo_impacto = True
                    jugador_agredido.tablero[yy][xx] = -v
                    jugador_agresor.tablero_ataque[yy][xx] = 1
                    
                    jugador_agresor.puntos += 2
                    if agresor == 1:
                        self.juego.impactos_j1 += 1
                    else:
                        self.juego.impactos_j2 += 1
                    
                    # Verificar si este impacto hundió el barco
                    if self.verificar_barco_hundido(jugador_agredido, v):
                        hubo_hundido = True
                
                elif v == 0:
                    # Disparo al agua
                    jugador_agredido.tablero[yy][xx] = -1
                    jugador_agresor.tablero_ataque[yy][xx] = 2
        
        # Determinar mensaje de resultado basado en lo ocurrido
        if hubo_hundido:
            return "El barco quedo totalmente hundido!"
        if hubo_impacto:
            return "Impactaste un barco!"
        
        return "Erraste"

class DisparoMisil(DisparoBase):
    """
    Clase para disparos de misil.
    Dispara en línea recta (horizontal o vertical) de 3 casillas.
    """
    def __init__(self, juego):
        super().__init__(juego)
    
    def disparar(self, x, y, orientacion, agresor, agredido):
        """
        Realiza un disparo de misil en línea de 3 casillas.
        """
        jugador_agresor, jugador_agredido = self.obtener_jugadores(agresor, agredido)
        
        # Verificar disponibilidad de misiles
        if jugador_agresor.misiles <= 0:
            return "NO DISPONIBLE"
        
        # Determinar objetivos según orientación
        if orientacion.upper() == 'H':
            # Horizontal: izquierda, centro, derecha
            targets = [(x-1, y), (x, y), (x+1, y)]
        else:  # 'V'
            # Vertical: arriba, centro, abajo
            targets = [(x, y-1), (x, y), (x, y+1)]
        
        # Verificar si parte del misil cae fuera del tablero
        fuera_limites = any(
            not self.validar_coordenadas(xx, yy) for xx, yy in targets
        )
        
        # Si cae fuera, pedir confirmación
        if fuera_limites:
            print("Aviso: Parte del misil caera fuera del mapa.")
            confirmacion = input("¿Desea continuar con el tiro? (S/N): ")
            if confirmacion.upper() == 'N':
                return "CANCELADO"
        
        # Consumir un misil del inventario
        jugador_agresor.misiles -= 1
        
        # Actualizar estadísticas globales
        if agresor == 1:
            self.juego.disparos_totales_j1 += 1
        else:
            self.juego.disparos_totales_j2 += 1
        
        hubo_impacto = False
        hubo_hundido = False
        
        # Disparar en las 3 casillas de la línea
        for xx, yy in targets:
            if not self.validar_coordenadas(xx, yy):
                continue
            
            v = jugador_agredido.tablero[yy][xx]
            
            if v > 0:
                # Impacto en barco
                hubo_impacto = True
                jugador_agredido.tablero[yy][xx] = -v
                jugador_agresor.tablero_ataque[yy][xx] = 1
                
                jugador_agresor.puntos += 2
                if agresor == 1:
                    self.juego.impactos_j1 += 1
                else:
                    self.juego.impactos_j2 += 1
                
                # Verificar si este impacto hundió el barco
                if self.verificar_barco_hundido(jugador_agredido, v):
                    hubo_hundido = True
            
            elif v == 0:
                # Disparo al agua
                jugador_agredido.tablero[yy][xx] = -1
                jugador_agresor.tablero_ataque[yy][xx] = 2
        
        # Determinar mensaje de resultado
        if hubo_hundido:
            return "Se ha hundido todo el barco!"
        if hubo_impacto:
            return "Le atinaste!"
        
        return "Fallaste"

class JuegoBatallaNaval:
    """
    Clase principal que controla el juego de Batalla Naval.
    """
    def __init__(self):
        self.jugador1 = None
        self.jugador2 = None
        self.disparos_totales_j1 = 0
        self.disparos_totales_j2 = 0
        self.impactos_j1 = 0
        self.impactos_j2 = 0
        
        # Inicializar tipos de disparo
        self.disparo_bala = DisparoBala(self)
        self.disparo_bomba = DisparoBomba(self)
        self.disparo_misil = DisparoMisil(self)
    
    def mostrar_graficas_finales(self):
        """Muestra gráficas simples con las estadísticas finales de la partida."""
        # Datos para las gráficas
        jugadores = [self.jugador1.apodo, self.jugador2.apodo]
        puntos = [self.jugador1.puntos, self.jugador2.puntos]
        barcos_hundidos = [6 - self.jugador1.barcos_restantes, 6 - self.jugador2.barcos_restantes]
        precision = [
            self.impactos_j1 / self.disparos_totales_j1 * 100 if self.disparos_totales_j1 > 0 else 0,
            self.impactos_j2 / self.disparos_totales_j2 * 100 if self.disparos_totales_j2 > 0 else 0
        ]
        
        # Crear figura con subgráficas
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle('Estadísticas Finales de la Partida', fontsize=16, fontweight='bold')
        
        # Gráfica 1: Puntos por jugador
        bars1 = ax1.bar(jugadores, puntos, color=['lightblue', 'lightcoral'])
        ax1.set_title('Puntos Obtenidos')
        ax1.set_ylabel('Puntos')
        # Añadir valores en las barras
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # Gráfica 2: Barcos hundidos
        bars2 = ax2.bar(jugadores, barcos_hundidos, color=['lightgreen', 'lightyellow'])
        ax2.set_title('Barcos Hundidos')
        ax2.set_ylabel('Cantidad')
        ax2.set_ylim(0, 6)
        # Añadir valores en las barras
        for bar in bars2:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # Gráfica 3: Precisión de disparos
        bars3 = ax3.bar(jugadores, precision, color=['lightsteelblue', 'lightsalmon'])
        ax3.set_title('Precisión de Disparos (%)')
        ax3.set_ylabel('Porcentaje')
        ax3.set_ylim(0, 100)
        # Añadir valores en las barras
        for bar in bars3:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom')
        
        # Gráfica 4: Disparos realizados
        disparos = [self.disparos_totales_j1, self.disparos_totales_j2]
        bars4 = ax4.bar(jugadores, disparos, color=['plum', 'lightseagreen'])
        ax4.set_title('Total de Disparos')
        ax4.set_ylabel('Cantidad')
        # Añadir valores en las barras
        for bar in bars4:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # Ajustar layout y mostrar
        plt.tight_layout()
        plt.show()
    
    def mostrar_resultado_final(self):
        """Muestra el resumen final de la partida con estadísticas."""
        print("\n\nResumen de la partida jugada :)\n\n")
        
        # Determinar ganador basado en barcos restantes
        if self.jugador2.barcos_restantes == 0:
            print(f"Ganador de la partida: {self.jugador1.apodo}")
            print(f"Perdedor de la partida: {self.jugador2.apodo}")
        else:
            print(f"Ganador de la partida: {self.jugador2.apodo}")
            print(f"Perdedor de la partida: {self.jugador1.apodo}")
        
        # Mostrar datos de ambos jugadores
        self._mostrar_datos_jugador(self.jugador1)
        self._mostrar_datos_jugador(self.jugador2)
        self._mostrar_flota_barcos()
        
        # Mostrar gráficas al final
        print("\nGenerando gráficas de estadísticas...")
        self.mostrar_graficas_finales()
        
        print("\nGracias por jugar Batalla Naval!")

    def _mostrar_datos_jugador(self, jugador):
        """Muestra las estadísticas de un jugador."""
        print(f"\n{jugador.nombre}")
        print(f"  Puntos obtenidos: {jugador.puntos}")
        print(f"  Barcos que sobrevivieron: {jugador.barcos_restantes}/6")
        print(f"  Bombas en el inventario: {jugador.bombas}")
        print(f"  Misiles en el inventario: {jugador.misiles}")

    def _mostrar_flota_barcos(self):
        """Muestra el estado de todos los barcos de ambos jugadores."""
        print("\nDatos sobre los barcos")
        
        for jugador in [self.jugador1, self.jugador2]:
            print(f"Flota de {jugador.apodo}")
            for barco in jugador.barcos_disponibles:
                estado = "Sigue vivo!" if barco.vivo else "Está derrotado"
                print(f"{barco.clase} -> {estado}")

    def imprimir_tablero(self, tablero_propio, tablero):
        """
        Imprime un tablero en formato legible.
        """
        # Imprimir encabezado con números de columnas
        print("  " + " ".join(str(i) for i in range(10)))
        
        # Imprimir filas con números de fila y contenido del tablero
        for i in range(10):
            print(f"{i} ", end="")
            for j in range(10):
                v = tablero[i][j]
                if tablero_propio:
                    # Vista del tablero propio: muestra barcos y disparos recibidos
                    if v == 0:
                        print(". ", end="")  # Agua
                    elif v > 0:
                        print(f"{v} ", end="")  # Barco vivo (muestra ID)
                    else:
                        print("* ", end="")  # Barco impactado
                else:
                    # Vista del tablero de ataque: solo muestra disparos realizados
                    if v == 0:
                        print(". ", end="")  # No disparado
                    elif v == 1:
                        print("! ", end="")  # Impacto
                    elif v == 2:
                        print("X ", end="")  # Fallo
                    else:
                        print(". ", end="")  # Caso por defecto
            print()  # Nueva línea después de cada fila

    def validar_coordenadas(self, x, y):
        """Valida que las coordenadas estén dentro del rango 0-9."""
        return 0 <= x <= 9 and 0 <= y <= 9

    def fin_del_juego(self):
        """Verifica si el juego ha terminado (algún jugador sin barcos)."""
        return self.jugador1.barcos_restantes == 0 or self.jugador2.barcos_restantes == 0

    def procesar_turno(self, num_jugador):
        """
        Procesa un turno completo para un jugador.
        """
        jugador = self.jugador1 if num_jugador == 1 else self.jugador2
        
        print(f"\n{'='*50}")
        print(f"Le toca a {jugador.apodo}")
        print(f"{'='*50}")
        
        # Mostrar el tablero propio al inicio de CADA turno
        print(f"\nTu tablero con la disposición de barcos:")
        self.imprimir_tablero(True, jugador.tablero)
        
        print(f"\nTablero de ataque del jugador {jugador.apodo}")
        self.imprimir_tablero(False, jugador.tablero_ataque)
        
        turno_completado = False
        
        # Bucle hasta que el jugador complete un disparo válido
        while not turno_completado:
            print(f"\nMuniciones disponibles:")
            print("1. Bala comun ∞")
            print(f"2. Bomba (quedan {jugador.bombas} disponible(s) para ser utilizadas)")
            print(f"3. Misil (quedan {jugador.misiles} disponible(s) para ser utilizadas)")
            
            try:
                opcion = int(input("Ingrese la opcion que desee: "))
            except ValueError:
                print("Opcion invalida. Escoja 1, 2 o 3.")
                continue
            
            if opcion == 1:
                # Disparo de bala común
                try:
                    x = int(input("Coordenada X (columna): "))
                    y = int(input("Coordenada Y (fila): "))
                except ValueError:
                    print("Coordenadas deben ser números.")
                    continue
                
                if not self.validar_coordenadas(x, y):
                    print("Coordenada fuera de rango (debe estar entre 0 y 9).")
                    continue
                
                # Realizar disparo y mostrar resultado
                resultado = self.disparo_bala.disparar(x, y, num_jugador, 2 if num_jugador == 1 else 1)
                print(f"Resultado: {resultado}")
                turno_completado = True
            
            elif opcion == 2:
                # Disparo de bomba
                if jugador.bombas <= 0:
                    print("No dispone de bombas. Escoja otra opcion.")
                    continue
                
                try:
                    x = int(input("Centro de la bomba X (columna): "))
                    y = int(input("Centro de la bomba Y (fila): "))
                except ValueError:
                    print("Coordenadas deben ser números.")
                    continue
                
                if not self.validar_coordenadas(x, y):
                    print("Coordenada fuera de rango (debe estar entre 0 y 9).")
                    continue
                
                resultado = self.disparo_bomba.disparar(x, y, num_jugador, 2 if num_jugador == 1 else 1)
                if resultado == "CANCELADO":
                    print("Tiro cancelado. Intente de nuevo.")
                    continue
                
                print(f"Resultado: {resultado}")
                turno_completado = True
            
            elif opcion == 3:
                # Disparo de misil
                if jugador.misiles <= 0:
                    print("No dispone de misiles. Escoja otra opcion.")
                    continue
                
                try:
                    x = int(input("Centro del misil X (columna): "))
                    y = int(input("Centro del misil Y (fila): "))
                    orientacion = input("Orientacion (H=horizontal, V=vertical): ").upper()
                except ValueError:
                    print("Coordenadas deben ser números.")
                    continue
                
                if not self.validar_coordenadas(x, y):
                    print("Coordenada fuera de rango (debe estar entre 0 y 9).")
                    continue
                
                if orientacion not in ['H', 'V']:
                    print("Orientacion invalida. Debe ser 'H' o 'V'.")
                    continue
                
                resultado = self.disparo_misil.disparar(x, y, orientacion, num_jugador, 2 if num_jugador == 1 else 1)
                if resultado == "CANCELADO":
                    print("Tiro cancelado. Intente de nuevo.")
                    continue
                
                print(f"Resultado: {resultado}")
                turno_completado = True
            
            else:
                print("Opcion invalida. Escoja 1, 2 o 3.")
        
        # Mostrar tablero de ataque actualizado después del disparo
        print(f"\nTABLERO DE ATAQUE ACTUALIZADO (vista de {jugador.apodo}):")
        self.imprimir_tablero(False, jugador.tablero_ataque)
        
        # Pausa antes de cambiar de turno
        input(f"\nPresiona Enter para pasar al siguiente turno...")

    def colocar_barcos_aleatoriamente(self, jugador):
        """
        Coloca todos los barcos de un jugador en posiciones aleatorias válidas.
        """
        for barco in jugador.barcos_disponibles:
            colocacion_exitosa = False
            
            # Intentar colocar el barco hasta encontrar una posición válida
            while not colocacion_exitosa:
                # Elegir orientación aleatoria
                orientacion = random.choice(['H', 'V'])
                
                if orientacion == 'H':
                    # Horizontal: calcular posición que quepa en el tablero
                    x_inicial = random.randint(0, 10 - barco.dimension)
                    y_inicial = random.randint(0, 9)
                    x_final = x_inicial + barco.dimension - 1
                    y_final = y_inicial
                else:
                    # Vertical: calcular posición que quepa en el tablero
                    x_inicial = random.randint(0, 9)
                    y_inicial = random.randint(0, 10 - barco.dimension)
                    x_final = x_inicial
                    y_final = y_inicial + barco.dimension - 1
                
                # Verificar si las posiciones están libres
                todas_libres = True
                
                if orientacion == 'H':
                    for x in range(x_inicial, x_final + 1):
                        if jugador.tablero[y_inicial][x] != 0:
                            todas_libres = False
                            break
                else:
                    for y in range(y_inicial, y_final + 1):
                        if jugador.tablero[y][x_inicial] != 0:
                            todas_libres = False
                            break
                
                # Si hay superposición, intentar con nueva posición
                if not todas_libres:
                    continue
                
                # Colocar el barco en el tablero
                if orientacion == 'H':
                    for x in range(x_inicial, x_final + 1):
                        jugador.tablero[y_inicial][x] = barco.id
                else:
                    for y in range(y_inicial, y_final + 1):
                        jugador.tablero[y][x_inicial] = barco.id
                
                barco.vivo = True
                colocacion_exitosa = True

    def ejecutar_juego(self):
        """Bucle principal del juego que maneja el menú y las partidas."""
        while True:
            print("\nMenu Principal")
            print("1. Nueva Partida")
            print("0. Salir")
            
            try:
                opcion = int(input("Opcion: "))
            except ValueError:
                print("Opcion invalida. Escoja una opcion valida (0 o 1).")
                continue
            
            if opcion == 1:
                self.nueva_partida()
            elif opcion == 0:
                print("\nHa salido.")
                break
            else:
                print("Opcion invalida. Escoja una opcion valida (0 o 1).")

    def nueva_partida(self):
        """Inicializa y comienza una nueva partida."""
        print("Vamos a empezar con nuestro juego!")
        
        # Obtener información de los jugadores
        nombre1 = input("Nombre jugador 1: ")
        apodo1 = input("Apodo del jugador 1: ")
        nombre2 = input("Nombre jugador 2: ")
        apodo2 = input("Apodo del jugador 2: ")
        
        # Crear objetos Jugador
        self.jugador1 = Jugador(nombre1, apodo1)
        self.jugador2 = Jugador(nombre2, apodo2)
        
        # Reiniciar estadísticas globales
        self.disparos_totales_j1 = 0
        self.disparos_totales_j2 = 0
        self.impactos_j1 = 0
        self.impactos_j2 = 0
        
        # Colocar barcos aleatoriamente para ambos jugadores
        print(f"\nColocando barcos aleatoriamente para {self.jugador1.apodo}...")
        self.colocar_barcos_aleatoriamente(self.jugador1)
        
        print(f"Colocando barcos aleatoriamente para {self.jugador2.apodo}...")
        self.colocar_barcos_aleatoriamente(self.jugador2)
        
        print("¡Todos los barcos han sido colocados! Comienza la partida.")
        
        # Iniciar el ciclo de juego
        self.jugar_partida()

    def jugar_partida(self):
        """Ejecuta el ciclo principal de la partida hasta que haya un ganador."""
        turno_actual = 1
        
        # Continuar hasta que algún jugador pierda todos sus barcos
        while not self.fin_del_juego():
            self.procesar_turno(turno_actual)
            
            # Verificar si el juego terminó después del turno
            if self.fin_del_juego():
                break
            
            # Cambiar turno al otro jugador
            turno_actual = 2 if turno_actual == 1 else 1
        
        # Mostrar resultados finales
        self.mostrar_resultado_final()

def main():
    """
    Función principal que inicia el juego.
    Muestra la pantalla de bienvenida y crea la instancia del juego.
    """
    print("----------------------------------------------------------------------------")
    print()
    print("   ____        _        _ _         _   _                  _ ")
    print("  | __ )  __ _| |_ __ _| | | __ _  | \\ | | __ ___   ____ _| |")
    print("  |  _ \\ / _` | __/ _` | | |/ _` | |  \\| |/ _` \\ \\ / / _` | |")
    print("  | |_) | (_| | || (_| | | | (_| | | |\\  | (_| |\\ V / (_| | |")
    print("  |____/ \\__,_|\\__\\__,_|_|_|\\__,_| |_| \\_|\\__,_| \\_/ \\__,_|_|")
    print()
    print("----------------------------------------------------------------------------")
    print("                         Por: Sergio y Julian                               ")
    print("----------------------------------------------------------------------------")
    
    # Crear instancia del juego y ejecutarlo
    juego = JuegoBatallaNaval()
    juego.ejecutar_juego()

if __name__ == "__main__":
    main()