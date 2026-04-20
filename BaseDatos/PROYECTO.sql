CREATE DATABASE LogisticaDB;
GO

USE LogisticaDB;
GO

-- MASTER KEY
CREATE MASTER KEY ENCRYPTION BY PASSWORD = 'MasterKey2026!';
GO

-- CERTIFICADO
CREATE CERTIFICATE CertLogistica
WITH SUBJECT = 'Certificado para cifrado de datos sensibles en la plataforma de logística';
GO

-- LLAVE SIMÉTRICA AES_256
CREATE SYMMETRIC KEY SK_Logistica
WITH ALGORITHM = AES_256
ENCRYPTION BY CERTIFICATE CertLogistica;
GO

--SECUENCIAS
CREATE SEQUENCE seq_clientes START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_repartidores START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_vehiculos START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_pedidos START WITH 1000 INCREMENT BY 1;
CREATE SEQUENCE seq_detalles START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_entregas START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_pagos START WITH 1 INCREMENT BY 1;


SELECT * FROM Clientes

--TABLA CLIENTES
CREATE TABLE Clientes (
    cliente_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_clientes,
    nombre_completo VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefono VARCHAR(20),
    direccion VARCHAR(150),
    tipo_documento VARCHAR(20),
    numero_documento VARBINARY(MAX), -- CIFRADO
    fecha_registro DATE DEFAULT GETDATE()
);
GO

--TABLA REPARTIDORES
CREATE TABLE Repartidores (
    repartidor_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_repartidores,
    nombre_completo VARCHAR(100),
    licencia_conducir VARBINARY(MAX), -- CIFRADO
    telefono VARCHAR(20),
    usuario VARCHAR(50),
    contrasena VARBINARY(MAX), -- CIFRADO
    estado VARCHAR(20) DEFAULT 'Activo'
);
GO

--TABLA VEHICULOS
CREATE TABLE Vehiculos (
    vehiculo_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_vehiculos,
    tipo VARCHAR(50),
    placa VARCHAR(20),
    capacidad DECIMAL(10,2),
    estado VARCHAR(20) DEFAULT 'Disponible'
);
GO

--TABLA PEDIDOS
CREATE TABLE Pedidos (
    pedido_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_pedidos,
    cliente_id INT NOT NULL,
    fecha_pedido DATETIME DEFAULT GETDATE(),
    direccion_entrega VARCHAR(150),
    estado VARCHAR(20) DEFAULT 'Pendiente',
    total DECIMAL(10,2),

    FOREIGN KEY (cliente_id) REFERENCES Clientes(cliente_id)
);
GO

--TABLA DETALLE_PEDIDO
CREATE TABLE Detalle_Pedidos (
    detalle_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_detalles,
    pedido_id INT NOT NULL,
    producto VARCHAR(100),
    cantidad INT,
    precio_unitario DECIMAL(10,2),
    subtotal AS (cantidad * precio_unitario) PERSISTED,

    FOREIGN KEY (pedido_id) REFERENCES Pedidos(pedido_id)
);
GO

--TABLA ENTREGAS
CREATE TABLE Entregas (
    entrega_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_entregas,
    pedido_id INT NOT NULL,
    repartidor_id INT NOT NULL,
    vehiculo_id INT NOT NULL,
    fecha_salida DATETIME DEFAULT GETDATE(),
    fecha_entrega DATETIME,
    estado VARCHAR(20) DEFAULT 'En tránsito',
    evidencia_entrega VARBINARY(MAX), -- CIFRADO

    FOREIGN KEY (pedido_id) REFERENCES Pedidos(pedido_id),
    FOREIGN KEY (repartidor_id) REFERENCES Repartidores(repartidor_id),
    FOREIGN KEY (vehiculo_id) REFERENCES Vehiculos(vehiculo_id)
);
GO

-- TABLA PAGOS
CREATE TABLE Pagos (
    pago_id INT PRIMARY KEY DEFAULT NEXT VALUE FOR seq_pagos,
    pedido_id INT NOT NULL,
    fecha_pago DATE DEFAULT GETDATE(),
    metodo_pago VARCHAR(30),
    referencia_pago VARBINARY(MAX), -- CIFRADO
    monto DECIMAL(10,2),

    FOREIGN KEY (pedido_id) REFERENCES Pedidos(pedido_id)
);
GO

--TABLA AUDITORIA
CREATE TABLE Auditoria (
    audit_id INT IDENTITY PRIMARY KEY,
    tabla VARCHAR(50),
    accion VARCHAR(20),
    registro_id INT,
    fecha DATETIME DEFAULT GETDATE(),
    usuario_bd VARCHAR(50),
    detalle VARCHAR(MAX)
);
GO

--TABLA ERRORES
CREATE TABLE Errores (
    error_id INT IDENTITY PRIMARY KEY,
    mensaje VARCHAR(MAX),
    fecha DATETIME DEFAULT GETDATE()
);
GO

--INDICES
CREATE UNIQUE INDEX idx_clientes_email ON Clientes(email);
GO
CREATE INDEX idx_pedidos_fecha ON Pedidos(fecha_pedido);
GO
CREATE INDEX idx_entregas_salida ON Entregas(fecha_salida);
GO
CREATE INDEX idx_entregas_entrega ON Entregas(fecha_entrega);
GO
CREATE INDEX idx_pagos_fecha ON Pagos(fecha_pago);
GO
CREATE INDEX idx_pedidos_estado ON Pedidos(estado);
GO
CREATE INDEX idx_repartidores_estado ON Repartidores(estado);
GO
CREATE INDEX idx_vehiculos_estado ON Vehiculos(estado);
GO
CREATE INDEX idx_entregas_estado ON Entregas(estado);
GO
CREATE INDEX idx_entregas_repartidor_estado ON Entregas(repartidor_id, estado);
GO
CREATE INDEX idx_pedidos_cliente ON Pedidos(cliente_id);
GO
CREATE INDEX idx_entregas_pedido ON Entregas(pedido_id);
GO
CREATE INDEX idx_pagos_pedido ON Pagos(pedido_id);
GO

--TRIGGERS
--TRIGGER DE AUDITORÍA PARA PEDIDOS
CREATE TRIGGER trg_Pedidos_Audit
ON Pedidos
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    INSERT INTO Auditoria (tabla, accion, registro_id, usuario_bd, detalle)
    SELECT
        'Pedidos',
        CASE 
            WHEN EXISTS(SELECT * FROM inserted) AND EXISTS(SELECT * FROM deleted) THEN 'UPDATE'
            WHEN EXISTS(SELECT * FROM inserted) THEN 'INSERT'
            ELSE 'DELETE'
        END,
        COALESCE(i.pedido_id, d.pedido_id),
        SYSTEM_USER,
        CONCAT('Estado:', COALESCE(i.estado, d.estado))
    FROM inserted i
    FULL JOIN deleted d ON i.pedido_id = d.pedido_id;
END;
GO

--TRIGGER DE AUDITORÍA PARA ENTREGAS
CREATE TRIGGER trg_Entregas_Audit
ON Entregas
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    INSERT INTO Auditoria (tabla, accion, registro_id, usuario_bd, detalle)
    SELECT
        'Entregas',
        CASE 
            WHEN EXISTS(SELECT * FROM inserted) AND EXISTS(SELECT * FROM deleted) THEN 'UPDATE'
            WHEN EXISTS(SELECT * FROM inserted) THEN 'INSERT'
            ELSE 'DELETE'
        END,
        COALESCE(i.entrega_id, d.entrega_id),
        SYSTEM_USER,
        CONCAT('Estado:', COALESCE(i.estado, d.estado))
    FROM inserted i
    FULL JOIN deleted d ON i.entrega_id = d.entrega_id;
END;
GO

--TRIGGER DE AUDITORÍA PARA PAGOS
CREATE TRIGGER trg_Pagos_Audit
ON Pagos
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    INSERT INTO Auditoria (tabla, accion, registro_id, usuario_bd, detalle)
    SELECT
        'Pagos',
        CASE 
            WHEN EXISTS(SELECT * FROM inserted) AND EXISTS(SELECT * FROM deleted) THEN 'UPDATE'
            WHEN EXISTS(SELECT * FROM inserted) THEN 'INSERT'
            ELSE 'DELETE'
        END,
        COALESCE(i.pago_id, d.pago_id),
        SYSTEM_USER,
        CONCAT('Monto:', COALESCE(i.monto, d.monto))
    FROM inserted i
    FULL JOIN deleted d ON i.pago_id = d.pago_id;
END;
GO

--TRIGGER CAMBIO AUTOMATICO DEL PEDIDO
CREATE TRIGGER trg_Update_Pedido_Entregado
ON Entregas
AFTER UPDATE
AS
BEGIN
    UPDATE Pedidos
    SET estado = 'Entregado'
    FROM Pedidos p
    INNER JOIN inserted i ON p.pedido_id = i.pedido_id
    WHERE i.estado = 'Entregado';
END;
GO

--TRIGGER PEDIDO PASA A RUTA
CREATE TRIGGER trg_Pedido_EnRuta
ON Entregas
AFTER INSERT
AS
BEGIN
    UPDATE Pedidos
    SET estado = 'En ruta'
    FROM Pedidos p
    INNER JOIN inserted i ON p.pedido_id = i.pedido_id;
END;
GO

--TRIGGER VALIDAR DISPONIBILIDAD DE REPARTIDOR Y VEHICULO
CREATE TRIGGER trg_Validar_Disponibilidad
ON Entregas
INSTEAD OF INSERT
AS
BEGIN
    DECLARE @repartidor INT, @vehiculo INT, @pedido INT;

    SELECT 
        @repartidor = repartidor_id,
        @vehiculo = vehiculo_id,
        @pedido = pedido_id
    FROM inserted;

    -- Validar repartidor
    IF (SELECT estado FROM Repartidores WHERE repartidor_id = @repartidor) <> 'Activo'
    BEGIN
        RAISERROR('El repartidor no está disponible.', 16, 1);
        RETURN;
    END

    -- Validar vehículo
    IF (SELECT estado FROM Vehiculos WHERE vehiculo_id = @vehiculo) <> 'Disponible'
    BEGIN
        RAISERROR('El vehículo no está disponible.', 16, 1);
        RETURN;
    END

    -- Si ambas validaciones pasan, ahora sí insertamos
    INSERT INTO Entregas (entrega_id, pedido_id, repartidor_id, vehiculo_id, fecha_salida, estado)
    SELECT 
        NEXT VALUE FOR seq_entregas, 
        pedido_id, repartidor_id, vehiculo_id, fecha_salida, estado
    FROM inserted;
END;
GO

--PIVOT
CREATE OR ALTER VIEW dbo.vw_Pivot_Entregas_Por_Mes
AS
SELECT
    p.repartidor_id,
    r.nombre_completo,
    ISNULL([1], 0)  AS Ene,
    ISNULL([2], 0)  AS Feb,
    ISNULL([3], 0)  AS Mar,
    ISNULL([4], 0)  AS Abr,
    ISNULL([5], 0)  AS May,
    ISNULL([6], 0)  AS Jun,
    ISNULL([7], 0)  AS Jul,
    ISNULL([8], 0)  AS Ago,
    ISNULL([9], 0)  AS Sep,
    ISNULL([10], 0) AS Oct,
    ISNULL([11], 0) AS Nov,
    ISNULL([12], 0) AS Dic
FROM (
    SELECT
        e.repartidor_id,
        MONTH(e.fecha_entrega) AS Mes,
        e.entrega_id
    FROM Entregas e
    WHERE e.fecha_entrega IS NOT NULL
) src
PIVOT (
    COUNT(entrega_id)
    FOR Mes IN ([1],[2],[3],[4],[5],[6],[7],[8],[9],[10],[11],[12])
) p
INNER JOIN Repartidores r
    ON r.repartidor_id = p.repartidor_id;
GO

--PROCEDIMIENTOS
--Registrar Cliente con Cifrado
CREATE PROCEDURE sp_registrar_cliente
    @nombre VARCHAR(100),
    @email VARCHAR(100),
    @telefono VARCHAR(20),
    @direccion VARCHAR(150),
    @tipo_doc VARCHAR(20),
    @numero_doc VARCHAR(200)
AS
BEGIN
    OPEN SYMMETRIC KEY SK_Logistica DECRYPTION BY CERTIFICATE CertLogistica;

    INSERT INTO Clientes (
        cliente_id, nombre_completo, email, telefono, direccion,
        tipo_documento, numero_documento
    )
    VALUES (
        NEXT VALUE FOR seq_clientes,
        @nombre,
        @email,
        @telefono,
        @direccion,
        @tipo_doc,
        EncryptByKey(Key_GUID('SK_Logistica'), @numero_doc)
    );

    CLOSE SYMMETRIC KEY SK_Logistica;
END;
GO

--Generar Pedido
CREATE PROCEDURE sp_generar_pedido
    @cliente_id INT,
    @direccion VARCHAR(150),
    @total DECIMAL(10,2)
AS
BEGIN
    DECLARE @pedido INT = NEXT VALUE FOR seq_pedidos;

    INSERT INTO Pedidos (pedido_id, cliente_id, direccion_entrega, total)
    VALUES (@pedido, @cliente_id, @direccion, @total);

    SELECT @pedido AS pedido_generado;
END;
GO

--Asignación Automática de Repartidor y Vehículo
CREATE PROCEDURE sp_asignar_repartidor_automatico
    @pedido_id INT
AS
BEGIN
    DECLARE @repartidor INT, @vehiculo INT;

    SELECT TOP 1 @repartidor = repartidor_id
    FROM Repartidores
    WHERE estado = 'Activo'
    ORDER BY NEWID();

    SELECT TOP 1 @vehiculo = vehiculo_id
    FROM Vehiculos
    WHERE estado = 'Disponible'
    ORDER BY NEWID();

    INSERT INTO Entregas (
        entrega_id, pedido_id, repartidor_id, vehiculo_id, fecha_salida, estado
    )
    VALUES (
        NEXT VALUE FOR seq_entregas,
        @pedido_id,
        @repartidor,
        @vehiculo,
        GETDATE(),
        'En tránsito'
    );

    SELECT @repartidor AS repartidor_asignado,
           @vehiculo AS vehiculo_asignado;
END;
GO

--Reporte de entregas por zona
CREATE PROCEDURE sp_reporte_entregas_zona
    @zona VARCHAR(100)
AS
BEGIN
    SELECT 
        e.entrega_id,
        p.pedido_id,
        p.direccion_entrega,
        e.estado,
        e.fecha_salida,
        e.fecha_entrega,
        r.nombre_completo AS repartidor
    FROM Entregas e
    INNER JOIN Pedidos p ON e.pedido_id = p.pedido_id
    INNER JOIN Repartidores r ON e.repartidor_id = r.repartidor_id
    WHERE p.direccion_entrega LIKE '%' + @zona + '%';
END;
GO

--PROCESO COMPLETO
CREATE PROCEDURE sp_proceso_completo
    @cliente_id INT,
    @direccion VARCHAR(150),
    @total DECIMAL(10,2),
    @monto DECIMAL(10,2),
    @metodo VARCHAR(30)
AS
BEGIN
    BEGIN TRY
        BEGIN TRAN;

        DECLARE @pedido INT = NEXT VALUE FOR seq_pedidos;
        DECLARE @entrega INT = NEXT VALUE FOR seq_entregas;
        DECLARE @pago INT = NEXT VALUE FOR seq_pagos;

        -- 1. Crear pedido
        INSERT INTO Pedidos (pedido_id, cliente_id, direccion_entrega, total)
        VALUES (@pedido, @cliente_id, @direccion, @total);

        -- 2. Asignar repartidor
        DECLARE @rep INT = (
            SELECT TOP 1 repartidor_id
            FROM Repartidores WHERE estado = 'Activo'
            ORDER BY NEWID()
        );

        DECLARE @veh INT = (
            SELECT TOP 1 vehiculo_id
            FROM Vehiculos WHERE estado = 'Disponible'
            ORDER BY NEWID()
        );

        INSERT INTO Entregas(entrega_id, pedido_id, repartidor_id, vehiculo_id, fecha_salida, estado)
        VALUES (@entrega, @pedido, @rep, @veh, GETDATE(), 'En tránsito');

        -- 3. Registrar pago
        OPEN SYMMETRIC KEY SK_Logistica DECRYPTION BY CERTIFICATE CertLogistica;

        INSERT INTO Pagos (pago_id, pedido_id, metodo_pago, monto, referencia_pago)
        VALUES (
            @pago,
            @pedido,
            @metodo,
            @monto,
            EncryptByKey(Key_GUID('SK_Logistica'), CONCAT('REF-', @pedido))
        );

        CLOSE SYMMETRIC KEY SK_Logistica;

        COMMIT;
    END TRY

    BEGIN CATCH
        ROLLBACK;

        INSERT INTO Errores (mensaje)
        VALUES (ERROR_MESSAGE());
    END CATCH
END;
GO
--
USE LogisticaDB;
GO

DECLARE @n INT = ISNULL((SELECT MAX(cliente_id) FROM Clientes), 0) + 1;

DECLARE @sql NVARCHAR(200) =
    N'ALTER SEQUENCE seq_clientes RESTART WITH ' + CAST(@n AS NVARCHAR(20));

EXEC sp_executesql @sql;
GO
----------------------------------------------------------------------------------------
--pruebas
--
USE LogisticaDB;
SELECT *
FROM Repartidores
ORDER BY repartidor_id DESC;
--
USE LogisticaDB;
SELECT TOP 5 cliente_id, email, numero_documento
FROM Clientes
ORDER BY cliente_id DESC;
--
USE LogisticaDB;
SELECT TOP 8 pedido_id, total
FROM Pedidos
WHERE estado = 'Entregado'
ORDER BY pedido_id DESC;

--
USE LogisticaDB;

SELECT 
  t.name AS TriggerName,
  OBJECT_NAME(t.parent_id) AS Tabla,
  t.is_instead_of_trigger AS EsInsteadOf
FROM sys.triggers t
WHERE t.is_ms_shipped = 0
ORDER BY Tabla, TriggerName;
--
USE LogisticaDB;

SELECT TOP 50
  audit_id, tabla, accion, registro_id, fecha, usuario_bd, detalle
FROM Auditoria
ORDER BY fecha DESC;
--
USE LogisticaDB;

SELECT TOP 50
  pedido_id, cliente_id, estado, total, fecha_pedido
FROM Pedidos
ORDER BY pedido_id DESC;
--
USE LogisticaDB;

SELECT TOP 50
  entrega_id, pedido_id, repartidor_id, vehiculo_id, estado, fecha_salida, fecha_entrega
FROM Entregas
ORDER BY entrega_id DESC;
--
USE LogisticaDB;
EXEC sp_helptext 'dbo.sp_proceso_completo';
--
USE LogisticaDB;

SELECT name AS StoredProcedure
FROM sys.procedures
WHERE is_ms_shipped = 0
ORDER BY name;
--
USE LogisticaDB;
EXEC sp_help 'dbo.Auditoria';
--
USE LogisticaDB;
SELECT TOP 50 * FROM Errores ORDER BY fecha DESC;
--
USE LogisticaDB;

SELECT name FROM sys.symmetric_keys WHERE name = 'SK_Logistica';
SELECT name FROM sys.certificates   WHERE name = 'CertLogistica';
--
USE LogisticaDB;

OPEN SYMMETRIC KEY SK_Logistica
DECRYPTION BY CERTIFICATE CertLogistica;

SELECT TOP 20
  entrega_id,
  pedido_id,
  DATALENGTH(evidencia_entrega) AS bytes_cifrados,
  CONVERT(VARCHAR(200), DecryptByKey(evidencia_entrega)) AS evidencia_descifrada
FROM Entregas
ORDER BY entrega_id DESC;

CLOSE SYMMETRIC KEY SK_Logistica;

--CASE
USE LogisticaDB;

SELECT
  c.cliente_id,
  c.nombre_completo,
  COUNT(p.pedido_id) AS total_pedidos,
  CASE
    WHEN COUNT(p.pedido_id) >= 6 THEN 'VIP'
    WHEN COUNT(p.pedido_id) >= 3 THEN 'Frecuente'
    WHEN COUNT(p.pedido_id) >= 1 THEN 'Ocasional'
    ELSE 'Sin pedidos'
  END AS categoria
FROM Clientes c
LEFT JOIN Pedidos p ON p.cliente_id = c.cliente_id
GROUP BY c.cliente_id, c.nombre_completo
ORDER BY total_pedidos DESC;

--RANK
USE LogisticaDB;

SELECT
  r.repartidor_id,
  r.nombre_completo,
  COUNT(e.entrega_id) AS total_entregas,
  RANK() OVER (ORDER BY COUNT(e.entrega_id) DESC) AS posicion
FROM Repartidores r
LEFT JOIN Entregas e ON e.repartidor_id = r.repartidor_id
GROUP BY r.repartidor_id, r.nombre_completo
ORDER BY total_entregas DESC;

--JOIN
USE LogisticaDB;

SELECT TOP 50
  p.pedido_id,
  c.nombre_completo AS cliente,
  p.estado AS estado_pedido,
  e.entrega_id,
  e.estado AS estado_entrega,
  r.nombre_completo AS repartidor,
  v.placa AS vehiculo,
  pg.pago_id,
  pg.metodo_pago,
  pg.monto
FROM Pedidos p
INNER JOIN Clientes c ON c.cliente_id = p.cliente_id
LEFT JOIN Entregas e  ON e.pedido_id = p.pedido_id
LEFT JOIN Repartidores r ON r.repartidor_id = e.repartidor_id
LEFT JOIN Vehiculos v ON v.vehiculo_id = e.vehiculo_id
LEFT JOIN Pagos pg ON pg.pedido_id = p.pedido_id
ORDER BY p.pedido_id DESC;
--
USE LogisticaDB;

SELECT TOP 10
  entrega_id, pedido_id, repartidor_id, vehiculo_id,
  estado, fecha_salida, fecha_entrega
FROM Entregas
ORDER BY entrega_id DESC;
--
USE LogisticaDB;

SELECT TOP 20
  e.entrega_id,
  e.pedido_id,
  e.estado AS estado_entrega,
  p.estado AS estado_pedido,
  e.fecha_entrega
FROM Entregas e
JOIN Pedidos p ON p.pedido_id = e.pedido_id
ORDER BY e.entrega_id DESC;
