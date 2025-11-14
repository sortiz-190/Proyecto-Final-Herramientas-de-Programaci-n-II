# Importar librerías necesarias
import random  # Para generar posiciones aleatorias de barcos
import matplotlib.pyplot as plt  # Para crear gráficas al final del juego

class Barco:
    """
    Clase que representa un barco en el juego de Batalla Naval.
    Cada barco tiene tipo, tamaño, identificación y estado (vivo/hundido)
    """
    def __init__(self, clase, dimension, id_barco, vivo=True):
        self.clase = clase  # Nombre del barco (ej: "Portaviones")
        self.dimension = dimension  # Tamaño en casillas (ej: 5 casillas)
        self.id = id_barco  # Número identificador único (1-6)
        self.vivo = vivo  # True si el barco sigue flotando, False si está hundido

class Jugador:
    """
    Clase que representa a un jugador en el juego.
    Guarda toda la información del jugador: nombre, puntuación, barcos, tableros, etc.
    """
    def __init__(self, nombre, apodo):
        self.nombre = nombre  # Nombre real del jugador
        self.apodo = apodo  # Apodo para mostrar durante el juego
        self.puntos = 0  # Puntuación acumulada durante la partida
        self.bombas = 1  # Cantidad de bombas disponibles (disparo en área)
        self.misiles = 2  # Cantidad de misiles disponibles (disparo en línea)
        self.barcos_restantes = 6  # Barcos que aún no han sido hundidos
        
        # Lista de tipos de barcos con sus características:
        # (nombre, tamaño, identificador)
        tipos_barcos = [
            ("Portaviones", 5, 1),      # Barco más grande, ID 1
            ("Buque de Guerra", 4, 2),   # Barco mediano, ID 2
            ("Submarino", 3, 3),         # Barco pequeño, ID 3
            ("Submarino", 3, 4),         # Barco pequeño, ID 4
            ("Lancha Rapida", 2, 5),     # Barco muy pequeño, ID 5
            ("Lancha Rapida", 2, 6)      # Barco muy pequeño, ID 6
        ]
        
        # Crear objetos Barco para cada tipo en la lista
        self.barcos_disponibles = [Barco(clase, dim, id_b) for clase, dim, id_b in tipos_barcos]
        
        # Crear tablero principal (10x10) donde se colocan los barcos propios
        # 0 = agua, número positivo = barco vivo, número negativo = barco impactado
        self.tablero = [[0 for _ in range(10)] for _ in range(10)]
        
        # Crear tablero de ataque (10x10) para registrar disparos al enemigo
        # 0 = no disparado, 1 = impacto, 2 = fallo
        self.tablero_ataque = [[0 for _ in range(10)] for _ in range(10)]

class DisparoBase:
    """
    Clase base para todos los tipos de disparo.
    Contiene funciones comunes que comparten bala, bomba y misil.
    """
    def __init__(self, juego):
        self.juego = juego  # Guardar referencia al juego principal
    
    def validar_coordenadas(self, x, y):
        """Verifica si las coordenadas están dentro del tablero (0-9)"""
        return 0 <= x <= 9 and 0 <= y <= 9  # True si están en rango, False si no
    
    def obtener_jugadores(self, agresor, agredido):
        """
        Obtiene los objetos Jugador basado en números (1 o 2)
        agresor = quien dispara, agredido = quien recibe el disparo
        """
        # Si agresor es 1, jugador_agresor es jugador1, sino jugador2
        jugador_agresor = self.juego.jugador1 if agresor == 1 else self.juego.jugador2
        # Si agredido es 1, jugador_agredido es jugador1, sino jugador2
        jugador_agredido = self.juego.jugador1 if agredido == 1 else self.juego.jugador2
        return jugador_agresor, jugador_agredido  # Devolver ambos jugadores
    
    def verificar_barco_hundido(self, jugador_agredido, id_barco):
        """
        Verifica si un barco ha sido completamente hundido
        Revisa si quedan casillas con el ID del barco en el tablero
        """
        # Revisar todas las casillas del tablero para ver si queda alguna parte del barco
        quedan_partes = any(
            jugador_agredido.tablero[i][j] == id_barco  # Buscar casillas con el ID del barco
            for i in range(10) for j in range(10)  # Revisar todas las filas y columnas
        )
        
        # Si no quedan partes del barco vivas...
        if not quedan_partes:
            # Buscar el barco en la lista de barcos disponibles
            for barco in jugador_agredido.barcos_disponibles:
                # Si encontramos el barco y todavía estaba marcado como vivo
                if barco.id == id_barco and barco.vivo:
                    barco.vivo = False  # Marcar barco como hundido
                    jugador_agredido.barcos_restantes -= 1  # Reducir contador de barcos
                    return True  # Devolver True indicando que se hundió un barco
        return False  # Devolver False si el barco no se hundió completamente

class DisparoBala(DisparoBase):
    """
    Clase para disparos de bala común.
    Dispara a una sola casilla del tablero enemigo.
    """
    def disparar(self, x, y, agresor, agredido):
        """
        Realiza un disparo de bala en una coordenada específica
        """
        # Primero verificar que las coordenadas estén dentro del tablero
        if not self.validar_coordenadas(x, y):
            return "No fue exitoso"  # Si están fuera, mensaje de error
        
        # Obtener los jugadores involucrados en el disparo
        jugador_agresor, jugador_agredido = self.obtener_jugadores(agresor, agredido)
        
        # Actualizar contador de disparos totales según quién dispara
        if agresor == 1:
            self.juego.disparos_totales_j1 += 1  # Jugador 1 dispara
        else:
            self.juego.disparos_totales_j2 += 1  # Jugador 2 dispara
        
        # Obtener lo que hay en la casilla objetivo (y = fila, x = columna)
        v = jugador_agredido.tablero[y][x]
        
        # CASO 1: Hay un barco en la casilla (valor positivo)
        if v > 0:
            # Marcar la casilla como impactada (valor negativo)
            jugador_agredido.tablero[y][x] = -v
            # Marcar en el tablero de ataque como impacto (1)
            jugador_agresor.tablero_ataque[y][x] = 1
            
            # Sumar puntos por impacto
            jugador_agresor.puntos += 2
            # Actualizar contador de impactos
            if agresor == 1:
                self.juego.impactos_j1 += 1
            else:
                self.juego.impactos_j2 += 1
            
            # Verificar si este impacto hundió completamente el barco
            if self.verificar_barco_hundido(jugador_agredido, v):
                jugador_agresor.puntos += 2  # Bonus extra por hundir barco
                return "se ha impactado todo el barco, por tanto quedó eliminado!"
            
            return "Le diste!"  # Mensaje de impacto normal
        
        # CASO 2: La casilla está vacía (agua)
        elif v == 0:
            # Marcar la casilla como agua impactada (-1)
            jugador_agredido.tablero[y][x] = -1
            # Marcar en el tablero de ataque como fallo (2)
            jugador_agresor.tablero_ataque[y][x] = 2
            # Restar punto por fallar
            jugador_agresor.puntos -= 1
            return "No le diste a nada"  # Mensaje de fallo
        
        # CASO 3: La casilla ya había sido disparada antes
        else:
            return "No fue exitoso"  # Mensaje de disparo inválido

class DisparoBomba(DisparoBase):
    """
    Clase para disparos de bomba.
    Dispara en un área 3x3 alrededor de las coordenadas especificadas.
    """
    def __init__(self, juego):
        super().__init__(juego)  # Llamar al constructor de la clase padre
    
    def disparar(self, x, y, agresor, agredido):
        """
        Realiza un disparo de bomba que afecta un área 3x3
        """
        # Obtener los jugadores involucrados
        jugador_agresor, jugador_agredido = self.obtener_jugadores(agresor, agredido)
        
        # Verificar si el jugador tiene bombas disponibles
        if jugador_agresor.bombas <= 0:
            return "NO DISPONIBLE"  # Mensaje si no tiene bombas
        
        # Verificar si alguna parte de la explosión cae fuera del tablero
        fuera_limites = any(
            not self.validar_coordenadas(x + dx, y + dy)  # Verificar cada casilla del área 3x3
            for dx in [-1, 0, 1] for dy in [-1, 0, 1]  # Todas las combinaciones alrededor del centro
        )
        
        # Si parte de la bomba cae fuera del tablero...
        if fuera_limites:
            print("Aviso: Parte de la bomba caera fuera del mapa.")
            # Preguntar al jugador si quiere continuar
            confirmacion = input("¿Desea continuar con el tiro? (S/N): ")
            if confirmacion.upper() == 'N':  # Si responde 'N' o 'n'
                return "CANCELADO"  # Cancelar el disparo
        
        # Restar una bomba del inventario del jugador
        jugador_agresor.bombas -= 1
        
        # Actualizar contador de disparos totales
        if agresor == 1:
            self.juego.disparos_totales_j1 += 1
        else:
            self.juego.disparos_totales_j2 += 1
        
        # Variables para rastrear lo que pasó en la explosión
        hubo_impacto = False  # Si se impactó algún barco
        hubo_hundido = False  # Si se hundió algún barco
        
        # Disparar en todas las casillas del área 3x3
        for dy in [-1, 0, 1]:  # Recorrer filas (-1=arriba, 0=centro, 1=abajo)
            for dx in [-1, 0, 1]:  # Recorrer columnas (-1=izquierda, 0=centro, 1=derecha)
                xx, yy = x + dx, y + dy  # Calcular coordenada actual
                
                # Saltar si la coordenada está fuera del tablero
                if not self.validar_coordenadas(xx, yy):
                    continue  # Ir a la siguiente coordenada
                
                # Obtener lo que hay en la casilla actual
                v = jugador_agredido.tablero[yy][xx]
                
                # Si hay un barco en esta casilla
                if v > 0:
                    hubo_impacto = True  # Marcar que hubo al menos un impacto
                    # Marcar casilla como impactada
                    jugador_agredido.tablero[yy][xx] = -v
                    # Marcar en tablero de ataque como impacto
                    jugador_agresor.tablero_ataque[yy][xx] = 1
                    
                    # Sumar puntos por impacto
                    jugador_agresor.puntos += 2
                    # Actualizar contador de impactos
                    if agresor == 1:
                        self.juego.impactos_j1 += 1
                    else:
                        self.juego.impactos_j2 += 1
                    
                    # Verificar si este impacto hundió el barco
                    if self.verificar_barco_hundido(jugador_agredido, v):
                        hubo_hundido = True  # Marcar que se hundió un barco
                
                # Si la casilla está vacía (agua)
                elif v == 0:
                    # Marcar como agua impactada
                    jugador_agredido.tablero[yy][xx] = -1
                    # Marcar en tablero de ataque como fallo
                    jugador_agresor.tablero_ataque[yy][xx] = 2
        
        # Devolver mensaje apropiado basado en lo que pasó
        if hubo_hundido:
            return "El barco quedo totalmente hundido!"  # Si se hundió barco
        if hubo_impacto:
            return "Impactaste un barco!"  # Si hubo impacto pero no hundimiento
        return "Erraste"  # Si no hubo ningún impacto

class DisparoMisil(DisparoBase):
    """
    Clase para disparos de misil.
    Dispara en línea recta (horizontal o vertical) de 3 casillas.
    """
    def __init__(self, juego):
        super().__init__(juego)  # Llamar al constructor de la clase padre
    
    def disparar(self, x, y, orientacion, agresor, agredido):
        """
        Realiza un disparo de misil en línea de 3 casillas
        """
        # Obtener los jugadores involucrados
        jugador_agresor, jugador_agredido = self.obtener_jugadores(agresor, agredido)
        
        # Verificar si el jugador tiene misiles disponibles
        if jugador_agresor.misiles <= 0:
            return "NO DISPONIBLE"  # Mensaje si no tiene misiles
        
        # Determinar qué casillas afectará el misil según la orientación
        if orientacion.upper() == 'H':  # Disparo horizontal
            # Afecta: izquierda, centro, derecha
            targets = [(x-1, y), (x, y), (x+1, y)]
        else:  # Disparo vertical ('V')
            # Afecta: arriba, centro, abajo
            targets = [(x, y-1), (x, y), (x, y+1)]
        
        # Verificar si alguna casilla del misil cae fuera del tablero
        fuera_limites = any(
            not self.validar_coordenadas(xx, yy) for xx, yy in targets  # Verificar cada objetivo
        )
        
        # Si parte del misil cae fuera del tablero...
        if fuera_limites:
            print("Aviso: Parte del misil caera fuera del mapa.")
            # Preguntar al jugador si quiere continuar
            confirmacion = input("¿Desea continuar con el tiro? (S/N): ")
            if confirmacion.upper() == 'N':  # Si responde 'N' o 'n'
                return "CANCELADO"  # Cancelar el disparo
        
        # Restar un misil del inventario del jugador
        jugador_agresor.misiles -= 1
        
        # Actualizar contador de disparos totales
        if agresor == 1:
            self.juego.disparos_totales_j1 += 1
        else:
            self.juego.disparos_totales_j2 += 1
        
        # Variables para rastrear lo que pasó con el misil
        hubo_impacto = False  # Si se impactó algún barco
        hubo_hundido = False  # Si se hundió algún barco
        
        # Disparar en cada una de las 3 casillas del misil
        for xx, yy in targets:  # Recorrer cada coordenada objetivo
            # Saltar si la coordenada está fuera del tablero
            if not self.validar_coordenadas(xx, yy):
                continue  # Ir a la siguiente coordenada
            
            # Obtener lo que hay en la casilla actual
            v = jugador_agredido.tablero[yy][xx]
            
            # Si hay un barco en esta casilla
            if v > 0:
                hubo_impacto = True  # Marcar que hubo al menos un impacto
                # Marcar casilla como impactada
                jugador_agredido.tablero[yy][xx] = -v
                # Marcar en tablero de ataque como impacto
                jugador_agresor.tablero_ataque[yy][xx] = 1
                
                # Sumar puntos por impacto
                jugador_agresor.puntos += 2
                # Actualizar contador de impactos
                if agresor == 1:
                    self.juego.impactos_j1 += 1
                else:
                    self.juego.impactos_j2 += 1
                
                # Verificar si este impacto hundió el barco
                if self.verificar_barco_hundido(jugador_agredido, v):
                    hubo_hundido = True  # Marcar que se hundió un barco
            
            # Si la casilla está vacía (agua)
            elif v == 0:
                # Marcar como agua impactada
                jugador_agredido.tablero[yy][xx] = -1
                # Marcar en tablero de ataque como fallo
                jugador_agresor.tablero_ataque[yy][xx] = 2
        
        # Devolver mensaje apropiado basado en lo que pasó
        if hubo_hundido:
            return "Se ha hundido todo el barco!"  # Si se hundió barco
        if hubo_impacto:
            return "Le atinaste!"  # Si hubo impacto pero no hundimiento
        return "Fallaste"  # Si no hubo ningún impacto

class JuegoBatallaNaval:
    """
    Clase principal que controla todo el juego de Batalla Naval.
    Maneja jugadores, turnos, y la lógica general del juego.
    """
    def __init__(self):
        # Inicializar variables del juego
        self.jugador1 = None  # Primer jugador (se creará más tarde)
        self.jugador2 = None  # Segundo jugador (se creará más tarde)
        self.disparos_totales_j1 = 0  # Contador de disparos del jugador 1
        self.disparos_totales_j2 = 0  # Contador de disparos del jugador 2
        self.impactos_j1 = 0  # Contador de impactos del jugador 1
        self.impactos_j2 = 0  # Contador de impactos del jugador 2
        
        # Crear objetos para los diferentes tipos de disparo
        self.disparo_bala = DisparoBala(self)   # Disparo simple de 1 casilla
        self.disparo_bomba = DisparoBomba(self) # Disparo en área 3x3
        self.disparo_misil = DisparoMisil(self) # Disparo en línea de 3 casillas
    
    def mostrar_graficas_finales(self):
        """
        Crea y muestra gráficas con las estadísticas finales del juego
        usando matplotlib
        """
        # Preparar datos para las gráficas
        jugadores = [self.jugador1.apodo, self.jugador2.apodo]  # Nombres de jugadores
        puntos = [self.jugador1.puntos, self.jugador2.puntos]   # Puntos de cada jugador
        # Barcos hundidos = 6 (total) - barcos que quedan vivos
        barcos_hundidos = [6 - self.jugador1.barcos_restantes, 6 - self.jugador2.barcos_restantes]
        # Calcular precisión: (impactos / disparos totales) * 100
        precision = [
            self.impactos_j1 / self.disparos_totales_j1 * 100 if self.disparos_totales_j1 > 0 else 0,
            self.impactos_j2 / self.disparos_totales_j2 * 100 if self.disparos_totales_j2 > 0 else 0
        ]
        
        # Crear una figura con 4 gráficas (2 filas x 2 columnas)
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
        fig.suptitle('Estadísticas Finales de la Partida', fontsize=16, fontweight='bold')
        
        # GRÁFICA 1: Puntos por jugador
        bars1 = ax1.bar(jugadores, puntos, color=['lightblue', 'lightcoral'])
        ax1.set_title('Puntos Obtenidos')
        ax1.set_ylabel('Puntos')
        # Añadir números sobre las barras
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # GRÁFICA 2: Barcos hundidos
        bars2 = ax2.bar(jugadores, barcos_hundidos, color=['lightgreen', 'lightyellow'])
        ax2.set_title('Barcos Hundidos')
        ax2.set_ylabel('Cantidad')
        ax2.set_ylim(0, 6)  # Límite de 0 a 6 (máximo de barcos)
        # Añadir números sobre las barras
        for bar in bars2:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # GRÁFICA 3: Precisión de disparos
        bars3 = ax3.bar(jugadores, precision, color=['lightsteelblue', 'lightsalmon'])
        ax3.set_title('Precisión de Disparos (%)')
        ax3.set_ylabel('Porcentaje')
        ax3.set_ylim(0, 100)  # Límite de 0% a 100%
        # Añadir porcentajes sobre las barras
        for bar in bars3:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%', ha='center', va='bottom')
        
        # GRÁFICA 4: Disparos realizados
        disparos = [self.disparos_totales_j1, self.disparos_totales_j2]
        bars4 = ax4.bar(jugadores, disparos, color=['plum', 'lightseagreen'])
        ax4.set_title('Total de Disparos')
        ax4.set_ylabel('Cantidad')
        # Añadir números sobre las barras
        for bar in bars4:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        # Ajustar el espaciado entre gráficas y mostrarlas
        plt.tight_layout()
        plt.show()
    
    def mostrar_resultado_final(self):
        """
        Muestra el resumen final de la partida con todos los resultados
        """
        print("\n\nResumen de la partida jugada :)\n\n")
        
        # Determinar quién ganó (quien tenga barcos restantes pierde)
        if self.jugador2.barcos_restantes == 0:  # Si jugador2 perdió todos sus barcos
            print(f"Ganador de la partida: {self.jugador1.apodo}")
            print(f"Perdedor de la partida: {self.jugador2.apodo}")
        else:  # Si jugador1 perdió todos sus barcos
            print(f"Ganador de la partida: {self.jugador2.apodo}")
            print(f"Perdedor de la partida: {self.jugador1.apodo}")
        
        # Mostrar estadísticas detalladas de cada jugador
        self._mostrar_datos_jugador(self.jugador1)
        self._mostrar_datos_jugador(self.jugador2)
        self._mostrar_flota_barcos()  # Mostrar estado de todos los barcos
        
        # Generar y mostrar las gráficas de estadísticas
        print("\nGenerando gráficas de estadísticas...")
        self.mostrar_graficas_finales()
        
        print("\nGracias por jugar Batalla Naval!")

    def _mostrar_datos_jugador(self, jugador):
        """Muestra las estadísticas de un jugador específico"""
        print(f"\n{jugador.nombre}")
        print(f"  Puntos obtenidos: {jugador.puntos}")
        print(f"  Barcos que sobrevivieron: {jugador.barcos_restantes}/6")
        print(f"  Bombas en el inventario: {jugador.bombas}")
        print(f"  Misiles en el inventario: {jugador.misiles}")

    def _mostrar_flota_barcos(self):
        """Muestra el estado (vivo/hundido) de todos los barcos de ambos jugadores"""
        print("\nDatos sobre los barcos")
        
        # Mostrar para cada jugador
        for jugador in [self.jugador1, self.jugador2]:
            print(f"Flota de {jugador.apodo}")
            # Mostrar cada barco y su estado
            for barco in jugador.barcos_disponibles:
                estado = "Sigue vivo!" if barco.vivo else "Está derrotado"
                print(f"{barco.clase} -> {estado}")

    def imprimir_tablero(self, tablero_propio, tablero):
        """
        Imprime un tablero en la consola de forma legible
        """
        # Imprimir números de columnas (0-9) en la parte superior
        print("  " + " ".join(str(i) for i in range(10)))
        
        # Imprimir cada fila del tablero
        for i in range(10):
            print(f"{i} ", end="")  # Imprimir número de fila
            for j in range(10):  # Recorrer cada columna
                v = tablero[i][j]  # Valor en la casilla actual
                
                if tablero_propio:  # Si es el tablero propio del jugador
                    if v == 0:
                        print(". ", end="")  # Agua sin tocar
                    elif v > 0:
                        print(f"{v} ", end="")  # Barco vivo (muestra ID)
                    else:
                        print("* ", end="")  # Barco impactado
                else:  # Si es el tablero de ataque (disparos al enemigo)
                    if v == 0:
                        print(". ", end="")  # No se ha disparado aquí
                    elif v == 1:
                        print("! ", end="")  # Impacto registrado
                    elif v == 2:
                        print("X ", end="")  # Fallo registrado
                    else:
                        print(". ", end="")  # Por defecto (no debería pasar)
            print()  # Nueva línea después de cada fila

    def validar_coordenadas(self, x, y):
        """Valida que las coordenadas estén dentro del rango 0-9"""
        return 0 <= x <= 9 and 0 <= y <= 9

    def fin_del_juego(self):
        """Verifica si el juego terminó (algún jugador sin barcos)"""
        return self.jugador1.barcos_restantes == 0 or self.jugador2.barcos_restantes == 0

    def procesar_turno(self, num_jugador):
        """
        Maneja un turno completo de un jugador
        """
        # Determinar qué jugador está jugando
        jugador = self.jugador1 if num_jugador == 1 else self.jugador2
        
        # Mostrar encabezado del turno
        print(f"\n{'='*50}")
        print(f"Le toca a {jugador.apodo}")
        print(f"{'='*50}")
        
        # Mostrar el tablero propio del jugador (sus barcos)
        print(f"\nTu tablero con la disposición de barcos:")
        self.imprimir_tablero(True, jugador.tablero)
        
        # Mostrar el tablero de ataque (disparos al enemigo)
        print(f"\nTablero de ataque del jugador {jugador.apodo}")
        self.imprimir_tablero(False, jugador.tablero_ataque)
        
        turno_completado = False  # Controlar cuando termina el turno
        
        # Bucle hasta que el jugador haga un disparo válido
        while not turno_completado:
            # Mostrar opciones de munición disponibles
            print(f"\nMuniciones disponibles:")
            print("1. Bala comun ∞")  # Disparo simple, ilimitado
            print(f"2. Bomba (quedan {jugador.bombas} disponible(s) para ser utilizadas)")  # Disparo en área
            print(f"3. Misil (quedan {jugador.misiles} disponible(s) para ser utilizadas)")  # Disparo en línea
            
            try:
                # Pedir al jugador que elija tipo de disparo
                opcion = int(input("Ingrese la opcion que desee: "))
            except ValueError:  # Si no ingresa un número
                print("Opcion invalida. Escoja 1, 2 o 3.")
                continue  # Volver a preguntar
            
            # OPCIÓN 1: Disparo de bala
            if opcion == 1:
                try:
                    # Pedir coordenadas para disparar
                    x = int(input("Coordenada X (columna): "))
                    y = int(input("Coordenada Y (fila): "))
                except ValueError:  # Si no ingresa números
                    print("Coordenadas deben ser números.")
                    continue  # Volver a preguntar
                
                # Verificar que las coordenadas estén en el tablero
                if not self.validar_coordenadas(x, y):
                    print("Coordenada fuera de rango (debe estar entre 0 y 9).")
                    continue  # Volver a preguntar
                
                # Realizar el disparo y mostrar resultado
                resultado = self.disparo_bala.disparar(x, y, num_jugador, 2 if num_jugador == 1 else 1)
                print(f"Resultado: {resultado}")
                turno_completado = True  # Terminar el turno
            
            # OPCIÓN 2: Disparo de bomba
            elif opcion == 2:
                # Verificar que tenga bombas disponibles
                if jugador.bombas <= 0:
                    print("No dispone de bombas. Escoja otra opcion.")
                    continue  # Volver a preguntar
                
                try:
                    # Pedir coordenadas centrales de la bomba
                    x = int(input("Centro de la bomba X (columna): "))
                    y = int(input("Centro de la bomba Y (fila): "))
                except ValueError:  # Si no ingresa números
                    print("Coordenadas deben ser números.")
                    continue  # Volver a preguntar
                
                # Verificar que las coordenadas estén en el tablero
                if not self.validar_coordenadas(x, y):
                    print("Coordenada fuera de rango (debe estar entre 0 y 9).")
                    continue  # Volver a preguntar
                
                # Realizar el disparo de bomba
                resultado = self.disparo_bomba.disparar(x, y, num_jugador, 2 if num_jugador == 1 else 1)
                if resultado == "CANCELADO":  # Si el jugador canceló
                    print("Tiro cancelado. Intente de nuevo.")
                    continue  # Volver a preguntar
                
                print(f"Resultado: {resultado}")
                turno_completado = True  # Terminar el turno
            
            # OPCIÓN 3: Disparo de misil
            elif opcion == 3:
                # Verificar que tenga misiles disponibles
                if jugador.misiles <= 0:
                    print("No dispone de misiles. Escoja otra opcion.")
                    continue  # Volver a preguntar
                
                try:
                    # Pedir coordenadas y orientación del misil
                    x = int(input("Centro del misil X (columna): "))
                    y = int(input("Centro del misil Y (fila): "))
                    orientacion = input("Orientacion (H=horizontal, V=vertical): ").upper()
                except ValueError:  # Si no ingresa números
                    print("Coordenadas deben ser números.")
                    continue  # Volver a preguntar
                
                # Verificar que las coordenadas estén en el tablero
                if not self.validar_coordenadas(x, y):
                    print("Coordenada fuera de rango (debe estar entre 0 y 9).")
                    continue  # Volver a preguntar
                
                # Verificar que la orientación sea válida
                if orientacion not in ['H', 'V']:
                    print("Orientacion invalida. Debe ser 'H' o 'V'.")
                    continue  # Volver a preguntar
                
                # Realizar el disparo de misil
                resultado = self.disparo_misil.disparar(x, y, orientacion, num_jugador, 2 if num_jugador == 1 else 1)
                if resultado == "CANCELADO":  # Si el jugador canceló
                    print("Tiro cancelado. Intente de nuevo.")
                    continue  # Volver a preguntar
                
                print(f"Resultado: {resultado}")
                turno_completado = True  # Terminar el turno
            
            else:  # Si eligió una opción inválida
                print("Opcion invalida. Escoja 1, 2 o 3.")
        
        # Mostrar el tablero de ataque actualizado después del disparo
        print(f"\nTABLERO DE ATAQUE ACTUALIZADO (vista de {jugador.apodo}):")
        self.imprimir_tablero(False, jugador.tablero_ataque)
        
        # Pausa antes de cambiar al siguiente jugador
        input(f"\nPresiona Enter para pasar al siguiente turno...")

    def colocar_barcos_aleatoriamente(self, jugador):
        """
        Coloca todos los barcos de un jugador en posiciones aleatorias
        asegurándose de que no se superpongan
        """
        # Colocar cada barco del jugador
        for barco in jugador.barcos_disponibles:
            colocacion_exitosa = False  # Controlar cuando se coloca exitosamente
            
            # Intentar colocar el barco hasta encontrar una posición válida
            while not colocacion_exitosa:
                # Elegir aleatoriamente orientación (Horizontal o Vertical)
                orientacion = random.choice(['H', 'V'])
                
                if orientacion == 'H':  # Barco horizontal
                    # Calcular posición inicial que permita que el barco quepa
                    x_inicial = random.randint(0, 10 - barco.dimension)  # No salirse por la derecha
                    y_inicial = random.randint(0, 9)  # Cualquier fila
                    x_final = x_inicial + barco.dimension - 1  # Posición final en X
                    y_final = y_inicial  # Misma fila (horizontal)
                else:  # Barco vertical
                    x_inicial = random.randint(0, 9)  # Cualquier columna
                    # Calcular posición inicial que permita que el barco quepa
                    y_inicial = random.randint(0, 10 - barco.dimension)  # No salirse por abajo
                    x_final = x_inicial  # Misma columna (vertical)
                    y_final = y_inicial + barco.dimension - 1  # Posición final en Y
                
                # Verificar si todas las casillas necesarias están libres
                todas_libres = True
                
                if orientacion == 'H':  # Para barcos horizontales
                    for x in range(x_inicial, x_final + 1):  # Revisar cada casilla en X
                        if jugador.tablero[y_inicial][x] != 0:  # Si hay otro barco
                            todas_libres = False  # Marcar como ocupado
                            break  # Dejar de revisar
                else:  # Para barcos verticales
                    for y in range(y_inicial, y_final + 1):  # Revisar cada casilla en Y
                        if jugador.tablero[y][x_inicial] != 0:  # Si hay otro barco
                            todas_libres = False  # Marcar como ocupado
                            break  # Dejar de revisar
                
                # Si hay superposición, intentar con nueva posición
                if not todas_libres:
                    continue  # Volver al inicio del while
                
                # COLOCAR EL BARCO en el tablero
                if orientacion == 'H':  # Para barcos horizontales
                    for x in range(x_inicial, x_final + 1):  # Para cada casilla en X
                        jugador.tablero[y_inicial][x] = barco.id  # Poner ID del barco
                else:  # Para barcos verticales
                    for y in range(y_inicial, y_final + 1):  # Para cada casilla en Y
                        jugador.tablero[y][x_inicial] = barco.id  # Poner ID del barco
                
                barco.vivo = True  # Marcar barco como vivo
                colocacion_exitosa = True  # Terminar bucle para este barco

    def ejecutar_juego(self):
        """
        Bucle principal del juego que muestra el menú y maneja las partidas
        """
        while True:  # Bucle infinito hasta que el usuario elija salir
            print("\nMenu Principal")
            print("1. Nueva Partida")
            print("0. Salir")
            
            try:
                # Pedir opción al usuario
                opcion = int(input("Opcion: "))
            except ValueError:  # Si no ingresa un número
                print("Opcion invalida. Escoja una opcion valida (0 o 1).")
                continue  # Volver a mostrar el menú
            
            if opcion == 1:
                self.nueva_partida()  # Iniciar nueva partida
            elif opcion == 0:
                print("\nHa salido.")  # Mensaje de despedida
                break  # Salir del bucle y terminar el juego
            else:
                print("Opcion invalida. Escoja una opcion valida (0 o 1).")

    def nueva_partida(self):
        """
        Prepara y comienza una nueva partida del juego
        """
        print("Vamos a empezar con nuestro juego!")
        
        # Pedir información de los jugadores
        nombre1 = input("Nombre jugador 1: ")
        apodo1 = input("Apodo del jugador 1: ")
        nombre2 = input("Nombre jugador 2: ")
        apodo2 = input("Apodo del jugador 2: ")
        
        # Crear objetos Jugador con la información proporcionada
        self.jugador1 = Jugador(nombre1, apodo1)
        self.jugador2 = Jugador(nombre2, apodo2)
        
        # Reiniciar estadísticas globales para nueva partida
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
        
        # Iniciar el ciclo de juego (turnos alternados)
        self.jugar_partida()

    def jugar_partida(self):
        """
        Ejecuta el ciclo principal de la partida hasta que haya un ganador
        """
        turno_actual = 1  # Empezar con el jugador 1
        
        # Continuar jugando hasta que alguien pierda todos sus barcos
        while not self.fin_del_juego():
            # Procesar turno del jugador actual
            self.procesar_turno(turno_actual)
            
            # Verificar si el juego terminó después de este turno
            if self.fin_del_juego():
                break  # Salir del bucle si el juego terminó
            
            # Cambiar al otro jugador (1 -> 2, 2 -> 1)
            turno_actual = 2 if turno_actual == 1 else 1
        
        # Mostrar resultados finales cuando termine la partida
        self.mostrar_resultado_final()

def main():
    """
    Función principal que inicia el juego
    Muestra la pantalla de bienvenida y arranca el programa
    """
    # Mostrar pantalla de bienvenida con arte ASCII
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
    
    # Crear una instancia del juego y comenzar
    juego = JuegoBatallaNaval()
    juego.ejecutar_juego()  # Iniciar el bucle principal del juego

# Punto de entrada del programa
if __name__ == "__main__":
    main()  # Ejecutar la función principal