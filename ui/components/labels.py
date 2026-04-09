"""Centralized Spanish UI labels for CryptoFlow DEX — zero hardcoded strings elsewhere."""


class Labels:
    """All visible text strings shown in the user interface, in Spanish.

    This class is never instantiated — use class-level attributes directly.
    """

    # App / nav
    APP_TITLE: str = "CryptoFlow DEX"
    APP_SUBTITLE: str = "Motor de Órdenes Simulado"
    NAV_TRADING: str = "Trading"
    NAV_ORDERS: str = "Mis Órdenes"
    NAV_TRADERS: str = "Operadores"
    NAV_REPORT: str = "Reporte"

    # Header stats
    STAT_TRADES: str = "Operaciones"
    STAT_VOLUME: str = "Volumen"
    STAT_VWAP: str = "VWAP"
    STAT_TRADERS: str = "Operadores"
    STAT_LIVE: str = "● EN VIVO"

    # OrderBookPanel
    ORDER_BOOK_TITLE: str = "Libro de Órdenes"
    BIDS_LABEL: str = "COMPRAS"
    ASKS_LABEL: str = "VENTAS"
    COL_PRICE: str = "PRECIO"
    COL_QTY: str = "CANTIDAD"
    COL_TOTAL: str = "TOTAL"
    SPREAD_LABEL: str = "Spread"

    # PlaceOrderForm
    FORM_TITLE: str = "Nueva Orden"
    LABEL_TRADER: str = "Operador"
    LABEL_SYMBOL: str = "Par"
    LABEL_SIDE: str = "Dirección"
    LABEL_TYPE: str = "Tipo"
    LABEL_PRICE: str = "Precio (USDT)"
    LABEL_QUANTITY: str = "Cantidad"
    SIDE_BUY: str = "COMPRA"
    SIDE_SELL: str = "VENTA"
    TYPE_LIMIT: str = "LÍMITE"
    TYPE_MARKET: str = "MERCADO"
    BTN_BUY: str = "Comprar"
    BTN_SELL: str = "Vender"
    MSG_MARKET_FILLED: str = "✓ Orden de mercado ejecutada — {n} operación(es)."
    MSG_LIMIT_PLACED: str = "✓ Orden límite colocada — {n} ejecución(es) inmediata(s)."

    # TradeFeed
    TRADE_FEED_TITLE: str = "Últimas Operaciones"
    FEED_COL_PAR: str = "PAR"
    FEED_COL_PRECIO: str = "PRECIO"
    FEED_COL_CANT: str = "CANT."
    FEED_COL_HORA: str = "HORA"

    # TraderCard
    CARD_BALANCE: str = "Saldo"
    CARD_PORTFOLIO: str = "Portafolio"
    CARD_OPEN_ORDERS: str = "Órdenes"
    CARD_PNL: str = "PnL Est."
    CARD_NO_PORTFOLIO: str = "Sin posiciones"
    CARD_USDT: str = "USDT"

    # OrdersView
    ORDERS_TITLE: str = "Órdenes Activas"
    BTN_REFRESH: str = "↻  Actualizar"
    COL_ORDER_ID: str = "ID"
    COL_TRADER: str = "Operador"
    COL_SYMBOL: str = "Par"
    COL_SIDE: str = "Lado"
    COL_FILLED: str = "Ejecutado"
    COL_STATUS: str = "Estado"
    COL_ACTIONS: str = ""
    TOOLTIP_CANCEL: str = "Cancelar orden"
    TOOLTIP_MODIFY: str = "Modificar orden"
    ORDERS_EMPTY: str = "No hay órdenes activas"

    # ModifyDialog
    DIALOG_MODIFY_TITLE: str = "Modificar Orden"
    DIALOG_NEW_PRICE: str = "Nuevo Precio"
    DIALOG_NEW_QTY: str = "Nueva Cantidad"
    BTN_CONFIRM: str = "Confirmar"
    BTN_CANCEL: str = "Cancelar"

    # TradersView
    TRADERS_TITLE: str = "Operadores Registrados"
    TRADERS_SUBTITLE: str = "Resumen de posiciones y saldos"

    # ReportView
    REPORT_TITLE: str = "Reporte de Sesión"
    REPORT_SUBTITLE: str = "Estadísticas acumuladas de la sesión actual"
    BTN_GENERATE: str = "Generar Reporte"
    REPORT_TOTAL_TRADES: str = "Total operaciones"
    REPORT_TOTAL_VOLUME: str = "Volumen total"
    REPORT_VWAP: str = "VWAP global"
    REPORT_SYMBOLS: str = "Pares operados"
    REPORT_BALANCES_TITLE: str = "Saldos de operadores"
    REPORT_OPEN_ORDERS: str = "Órdenes abiertas"
    REPORT_RECENT_TITLE: str = "Últimas operaciones"

    # TradingView
    TRADING_TITLE: str = "CryptoFlow DEX"
    LABEL_SYMBOL_SELECTOR: str = "Par"
    LAST_PRICE_LABEL: str = "Último precio"
