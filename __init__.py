"""
Sistema DUAT Completo - Plugin QGIS
Versão 2.0 - Completa e Responsiva
"""

def classFactory(iface):
    from .duat_plugin import DUATPlugin
    return DUATPlugin(iface)
