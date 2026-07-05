import csv
import ctypes
import html
import json
import math
import re
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from ctypes import wintypes
import tkinter as tk
import urllib.parse
import urllib.request
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import ttk
from xml.etree import ElementTree


APP_VERSION = "1.0"
GITHUB_URL = "https://github.com/Yusuf-Tarlak"
POLL_MS = 2000
WMI_POLL_MS = 30000
CHART_POINTS = 240
POWER_UNAVAILABLE = -2147483648
APP_DIR = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
LOG_FILE = APP_DIR / "olcumler.csv"
REPORT_FILE = APP_DIR / "pil_raporu.json"
CONFIG_FILE = APP_DIR / "ayarlar.json"

LANG_ORDER = ("tr", "en", "de", "fr", "es", "ru")
LANGUAGE_NAMES = {
    "tr": "Türkçe",
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "ru": "Русский",
}

TEXTS = {
    "app_title": ("VoltGuard", "VoltGuard", "VoltGuard", "VoltGuard", "VoltGuard", "VoltGuard"),
    "subtitle": (
        "Laptop pilinin şarj alırken bildirdiği volt, watt, amper ve kapasite değerleri",
        "Voltage, wattage, current and capacity reported by the laptop battery",
        "Vom Laptop-Akku gemeldete Spannungs-, Watt-, Strom- und Kapazitätswerte",
        "Tension, puissance, courant et capacité signalés par la batterie du portable",
        "Voltaje, potencia, corriente y capacidad informados por la batería del portátil",
        "Напряжение, мощность, ток и ёмкость, сообщаемые батареей ноутбука",
    ),
    "card_power": ("Güç", "Power", "Leistung", "Puissance", "Potencia", "Мощность"),
    "card_battery": ("Pil", "Battery", "Akku", "Batterie", "Batería", "Батарея"),
    "card_eta_full": ("Tam dolma", "Full charge", "Vollladung", "Charge complète", "Carga completa", "Полная зарядка"),
    "card_eta_empty": ("Kalan süre", "Time left", "Restzeit", "Temps restant", "Tiempo restante", "Осталось времени"),
    "card_state": ("Durum", "Status", "Status", "État", "Estado", "Статус"),
    "card_voltage": ("Voltaj", "Voltage", "Spannung", "Tension", "Voltaje", "Напряжение"),
    "card_current": ("Akım", "Current", "Strom", "Courant", "Corriente", "Ток"),
    "card_capacity": ("Kapasite", "Capacity", "Kapazität", "Capacité", "Capacidad", "Ёмкость"),
    "card_health": ("Pil sağlığı", "Battery health", "Akkuzustand", "Santé batterie", "Salud de batería", "Состояние батареи"),
    "card_source": ("Kaynak", "Source", "Quelle", "Source", "Fuente", "Источник"),
    "card_windows": ("Windows gücü", "Windows power", "Windows-Leistung", "Puissance Windows", "Potencia Windows", "Мощность Windows"),
    "card_own": ("Bizim ölçüm", "Our estimate", "Eigene Messung", "Notre estimation", "Nuestra estimación", "Наша оценка"),
    "card_internet": ("İnternet", "Internet", "Internet", "Internet", "Internet", "Интернет"),
    "card_usb": ("USB aygıt", "USB devices", "USB-Geräte", "Périph. USB", "Dispositivos USB", "USB-устройства"),
    "card_hub": ("Hub", "Hubs", "Hubs", "Hubs", "Hubs", "Хабы"),
    "card_controller": ("Denetleyici", "Controllers", "Controller", "Contrôleurs", "Controladores", "Контроллеры"),
    "card_port_watt": ("Port watt", "Port watts", "Port-Watt", "Watts par port", "Vatios por puerto", "Ватты порта"),
    "card_cycles": ("Döngü", "Cycles", "Zyklen", "Cycles", "Ciclos", "Циклы"),
    "card_log": ("Kayıt", "Log", "Protokoll", "Journal", "Registro", "Журнал"),
    "card_report": ("Kendi rapor", "Own report", "Eigener Bericht", "Rapport interne", "Informe propio", "Свой отчёт"),
    "card_model": ("Model", "Model", "Modell", "Modèle", "Modelo", "Модель"),
    "trend_first": ("İlk referans", "First reference", "Erste Referenz", "Première référence", "Primera referencia", "Первый ориентир"),
    "trend_now": ("Şimdiki", "Current", "Aktuell", "Actuel", "Actual", "Текущая"),
    "trend_wear": ("Yıpranma", "Wear", "Verschleiß", "Usure", "Desgaste", "Износ"),
    "trend_data": ("Veri", "Data", "Daten", "Données", "Datos", "Данные"),
    "tab_detail": ("Detay", "Details", "Details", "Détails", "Detalles", "Детали"),
    "tab_trend": ("Sağlık trendi", "Health trend", "Zustandstrend", "Tendance santé", "Tendencia de salud", "Тренд состояния"),
    "tab_sources": ("Kaynaklar", "Sources", "Quellen", "Sources", "Fuentes", "Источники"),
    "tab_ports": ("Portlar", "Ports", "Anschlüsse", "Ports", "Puertos", "Порты"),
    "tab_report": ("Rapor", "Report", "Bericht", "Rapport", "Informe", "Отчёт"),
    "chart_title": ("Son ölçümler", "Recent readings", "Letzte Messungen", "Mesures récentes", "Mediciones recientes", "Последние измерения"),
    "range_1h": ("1 saat", "1 hour", "1 Stunde", "1 heure", "1 hora", "1 час"),
    "range_24h": ("24 saat", "24 hours", "24 Stunden", "24 heures", "24 horas", "24 часа"),
    "range_week": ("1 hafta", "1 week", "1 Woche", "1 semaine", "1 semana", "1 неделя"),
    "chart_empty": (
        "Bu aralıktaki ölçüm henüz yok; veri biriktikçe grafik burada görünür.",
        "No readings in this range yet; the chart fills in as data accumulates.",
        "Noch keine Messungen in diesem Zeitraum; das Diagramm füllt sich mit der Zeit.",
        "Pas encore de mesures sur cette période ; le graphique se remplit avec le temps.",
        "Aún no hay mediciones en este rango; el gráfico se llena con el tiempo.",
        "В этом диапазоне пока нет измерений; график заполнится со временем.",
    ),
    "trend_canvas_title": (
        "Tam dolu kapasite (Wh)", "Full charge capacity (Wh)", "Vollladekapazität (Wh)",
        "Capacité pleine charge (Wh)", "Capacidad de carga completa (Wh)", "Ёмкость полного заряда (Wh)",
    ),
    "trend_empty": (
        "Kapasite geçmişi CSV kayıtlarından okunur; günler biriktikçe çizgi oluşur.",
        "Capacity history is read from CSV logs; the line forms as days accumulate.",
        "Der Kapazitätsverlauf stammt aus den CSV-Protokollen; die Linie entsteht mit den Tagen.",
        "L'historique de capacité provient des journaux CSV ; la ligne se forme au fil des jours.",
        "El historial de capacidad proviene de los registros CSV; la línea se forma con los días.",
        "История ёмкости берётся из CSV-журналов; линия появится по мере накопления дней.",
    ),
    "ref_label": ("Referans", "Reference", "Referenz", "Référence", "Referencia", "Ориентир"),
    "usb_list_title": ("USB listesi", "USB list", "USB-Liste", "Liste USB", "Lista USB", "Список USB"),
    "unsupported": ("Desteklenmiyor", "Not supported", "Nicht unterstützt", "Non pris en charge", "No compatible", "Не поддерживается"),
    "calculating": ("Hesaplanıyor", "Calculating", "Wird berechnet", "Calcul en cours", "Calculando", "Вычисляется"),
    "no_capacity": ("Kapasite yok", "No capacity data", "Keine Kapazitätsdaten", "Pas de données de capacité", "Sin datos de capacidad", "Нет данных о ёмкости"),
    "full": ("Dolu", "Full", "Voll", "Pleine", "Llena", "Заряжена"),
    "hr": ("sa", "h", "Std", "h", "h", "ч"),
    "min": ("dk", "min", "Min", "min", "min", "мин"),
    "status_charging": ("Şarj alıyor", "Charging", "Lädt", "En charge", "Cargando", "Заряжается"),
    "status_plugged": ("Prize takılı", "Plugged in", "Am Netz", "Branché", "Enchufado", "Подключено к сети"),
    "status_battery": ("Bataryadan çalışıyor", "Running on battery", "Läuft im Akkubetrieb", "Sur batterie", "Con batería", "Работает от батареи"),
    "status_reading": ("Durum okunuyor", "Reading status", "Status wird gelesen", "Lecture de l'état", "Leyendo estado", "Чтение состояния"),
    "last_update": ("Son güncelleme", "Last update", "Letzte Aktualisierung", "Dernière mise à jour", "Última actualización", "Последнее обновление"),
    "state_charge": ("Şarj", "Charging", "Laden", "Charge", "Carga", "Зарядка"),
    "state_ac": ("AC", "AC", "AC", "AC", "AC", "Сеть"),
    "state_battery": ("Pil", "Battery", "Akku", "Batterie", "Batería", "Батарея"),
    "state_error": ("Hata", "Error", "Fehler", "Erreur", "Error", "Ошибка"),
    "state_unknown": ("Bilinmiyor", "Unknown", "Unbekannt", "Inconnu", "Desconocido", "Неизвестно"),
    "hint_voltage": ("Pil voltajı", "Battery voltage", "Akkuspannung", "Tension batterie", "Voltaje de batería", "Напряжение батареи"),
    "hint_current": ("Watt / volt hesabı", "Watts / volts", "Watt / Volt", "Watts / volts", "Vatios / voltios", "Ватт / вольт"),
    "hint_eta_full": ("Mevcut güce göre tahmin", "Estimate at current power", "Schätzung bei aktueller Leistung", "Estimation à la puissance actuelle", "Estimación con potencia actual", "Оценка при текущей мощности"),
    "hint_eta_empty": ("Mevcut tüketime göre tahmin", "Estimate at current draw", "Schätzung bei aktuellem Verbrauch", "Estimation à la consommation actuelle", "Estimación con consumo actual", "Оценка при текущем расходе"),
    "hint_cycles": ("Şarj döngü sayısı", "Charge cycle count", "Ladezyklen", "Nombre de cycles", "Ciclos de carga", "Число циклов зарядки"),
    "hint_cycles_missing": (
        "Bu laptopun pili döngü sayısını bildirmiyor",
        "This laptop's battery does not report cycle count",
        "Der Akku dieses Laptops meldet keine Ladezyklen",
        "La batterie de ce portable ne signale pas les cycles",
        "La batería de este portátil no informa los ciclos",
        "Батарея этого ноутбука не сообщает число циклов",
    ),
    "rows": ("satır", "rows", "Zeilen", "lignes", "filas", "строк"),
    "hint_usb": ("Windows USB aygıtları", "Windows USB devices", "Windows-USB-Geräte", "Périphériques USB Windows", "Dispositivos USB de Windows", "USB-устройства Windows"),
    "hint_hub": ("USB hub / kök hub", "USB hubs / root hubs", "USB-Hubs / Root-Hubs", "Hubs USB / racines", "Hubs USB / raíz", "USB-хабы / корневые"),
    "hint_controller": ("USB denetleyicileri", "USB controllers", "USB-Controller", "Contrôleurs USB", "Controladores USB", "USB-контроллеры"),
    "no_support": ("Destek yok", "Not supported", "Keine Unterstützung", "Non pris en charge", "Sin soporte", "Нет поддержки"),
    "hint_port_watt": ("Windows port başı watt vermiyor", "Windows gives no per-port watts", "Windows liefert keine Watt pro Port", "Windows ne donne pas les watts par port", "Windows no da vatios por puerto", "Windows не сообщает ватты по портам"),
    "hint_own": ("Kapasite değişiminden", "From capacity change", "Aus Kapazitätsänderung", "D'après la variation de capacité", "Del cambio de capacidad", "По изменению ёмкости"),
    "battery_fallback": ("Pil", "Battery", "Akku", "Batterie", "Batería", "Батарея"),
    "rate_estimated": ("Kapasite değişiminden hesaplanan tahmin", "Estimated from capacity change", "Aus Kapazitätsänderung geschätzt", "Estimé d'après la variation de capacité", "Estimado del cambio de capacidad", "Оценка по изменению ёмкости"),
    "rate_zero": ("Sürücü 0 W bildiriyor; kapasite değişimi bekleniyor", "Driver reports 0 W; waiting for capacity change", "Treiber meldet 0 W; warte auf Kapazitätsänderung", "Le pilote signale 0 W ; en attente de variation", "El controlador informa 0 W; esperando cambio", "Драйвер сообщает 0 Вт; ожидание изменения ёмкости"),
    "rate_none": ("Bu laptop anlık watt oranını bildirmiyor", "This laptop does not report live wattage", "Dieser Laptop meldet keine Live-Wattzahl", "Ce portable ne signale pas la puissance en direct", "Este portátil no informa vatios en vivo", "Этот ноутбук не сообщает мгновенную мощность"),
    "rate_full": (
        "Pil dolu; pile güç akmıyor",
        "Battery full; no power flowing",
        "Akku voll; kein Stromfluss",
        "Batterie pleine ; aucun flux d'énergie",
        "Batería llena; sin flujo de energía",
        "Батарея заряжена; ток не течёт",
    ),
    "rate_in": ("Pile giren tahmini güç", "Estimated power into battery", "Geschätzte Ladeleistung", "Puissance estimée vers la batterie", "Potencia estimada hacia la batería", "Оценочная мощность зарядки"),
    "rate_out": ("Pilden çıkan tahmini güç", "Estimated power out of battery", "Geschätzte Entladeleistung", "Puissance estimée depuis la batterie", "Potencia estimada desde la batería", "Оценочная мощность разрядки"),
    "src_none": ("Yok", "None", "Keine", "Aucune", "Ninguna", "Нет"),
    "src_estimate": ("Tahmin", "Estimate", "Schätzung", "Estimation", "Estimación", "Оценка"),
    "src_driver": ("Sürücü", "Driver", "Treiber", "Pilote", "Controlador", "Драйвер"),
    "srch_capacity": ("Kapasite farkından", "From capacity delta", "Aus Kapazitätsdifferenz", "D'après l'écart de capacité", "De la diferencia de capacidad", "По разнице ёмкости"),
    "srch_hidden": ("Windows anlık gücü gizliyor olabilir", "Windows may hide live power", "Windows verbirgt evtl. die Live-Leistung", "Windows masque peut-être la puissance en direct", "Windows puede ocultar la potencia en vivo", "Windows может скрывать мгновенную мощность"),
    "srch_wmi": ("Windows WMI/CIM", "Windows WMI/CIM", "Windows WMI/CIM", "Windows WMI/CIM", "Windows WMI/CIM", "Windows WMI/CIM"),
    "winp_none": ("Windows oran vermedi", "Windows gave no rate", "Windows lieferte keine Rate", "Windows n'a donné aucun taux", "Windows no dio tasa", "Windows не дал значение"),
    "winp_zero": ("Windows 0 W bildiriyor", "Windows reports 0 W", "Windows meldet 0 W", "Windows signale 0 W", "Windows informa 0 W", "Windows сообщает 0 Вт"),
    "net_waiting": ("Bekliyor", "Waiting", "Wartet", "En attente", "Esperando", "Ожидание"),
    "net_searching": ("Aranıyor", "Searching", "Sucht", "Recherche", "Buscando", "Поиск"),
    "net_no_model": ("Model yok", "No model", "Kein Modell", "Pas de modèle", "Sin modelo", "Нет модели"),
    "net_free_api": ("Ücretsiz API", "Free API", "Freie API", "API gratuite", "API gratuita", "Бесплатный API"),
    "net_not_found": ("Wh bulunamadı", "Wh not found", "Wh nicht gefunden", "Wh introuvable", "Wh no encontrado", "Wh не найдено"),
    "net_offline": ("İnternet yok", "No internet", "Kein Internet", "Pas d'internet", "Sin internet", "Нет интернета"),
    "net_hint": ("Model kapasitesi aranır", "Looks up model capacity", "Sucht Modellkapazität", "Recherche la capacité du modèle", "Busca capacidad del modelo", "Ищет ёмкость модели"),
    "model_unknown": ("Bilinmiyor", "Unknown", "Unbekannt", "Inconnu", "Desconocido", "Неизвестно"),
    "model_none": ("Windows model bilgisi yok", "No model info from Windows", "Keine Modellinfo von Windows", "Pas d'info modèle de Windows", "Sin info de modelo de Windows", "Windows не дал данных о модели"),
    "full_capacity": ("Tam dolu kapasite", "Full charge capacity", "Vollladekapazität", "Capacité pleine charge", "Capacidad de carga completa", "Ёмкость полного заряда"),
    "full_capacity_missing": ("Tam dolu kapasite okunamadı", "Could not read full charge capacity", "Vollladekapazität nicht lesbar", "Capacité pleine charge illisible", "No se pudo leer la capacidad", "Не удалось прочитать ёмкость"),
    "new_report": ("Yeni rapor", "New report", "Neuer Bericht", "Nouveau rapport", "Informe nuevo", "Новый отчёт"),
    "health_waiting": ("Kendi raporu veri bekliyor", "Own report awaiting data", "Eigener Bericht wartet auf Daten", "Rapport interne en attente de données", "Informe propio esperando datos", "Свой отчёт ждёт данных"),
    "src_windows_initial": ("Windows ilk referans", "Windows first reference", "Windows-Erstreferenz", "Première référence Windows", "Primera referencia de Windows", "Первый ориентир Windows"),
    "src_own_max": ("Kendi maksimum", "Own maximum", "Eigenes Maximum", "Maximum interne", "Máximo propio", "Свой максимум"),
    "own_started": ("Kendi raporu başladı", "Own report started", "Eigener Bericht gestartet", "Rapport interne démarré", "Informe propio iniciado", "Свой отчёт начат"),
    "own_max_hint": ("Kendi maksimuma göre", "Based on own maximum", "Nach eigenem Maximum", "Selon le maximum interne", "Según máximo propio", "По своему максимуму"),
    "health_good": ("İyi durumda", "In good shape", "In gutem Zustand", "En bon état", "En buen estado", "В хорошем состоянии"),
    "health_normal": ("Normal yıpranma", "Normal wear", "Normaler Verschleiß", "Usure normale", "Desgaste normal", "Нормальный износ"),
    "health_high": ("Yıpranma yüksek", "High wear", "Hoher Verschleiß", "Usure élevée", "Desgaste alto", "Высокий износ"),
    "report_none": ("Yok", "None", "Keiner", "Aucun", "Ninguno", "Нет"),
    "report_measurements": ("ölçüm", "samples", "Messungen", "mesures", "mediciones", "измерений"),
    "usb_none": ("Windows USB aygıtı bildirmedi.", "Windows reported no USB devices.", "Windows meldete keine USB-Geräte.", "Windows n'a signalé aucun périphérique USB.", "Windows no informó dispositivos USB.", "Windows не сообщил об USB-устройствах."),
    "usb_more": ("aygıt daha", "more devices", "weitere Geräte", "autres périphériques", "dispositivos más", "ещё устройств"),
    "usb_note": (
        "Not: Windows çoğu laptopta port başı çıkış watt değerini paylaşmaz. Gerçek USB-C/PD çıkış gücü için portun PD telemetrisi veya harici USB-C wattmetre gerekir.",
        "Note: Windows does not expose per-port output wattage on most laptops. Measuring real USB-C/PD output requires PD telemetry or an external USB-C power meter.",
        "Hinweis: Windows gibt auf den meisten Laptops keine Watt pro Port aus. Für echte USB-C/PD-Leistung sind PD-Telemetrie oder ein externes USB-C-Messgerät nötig.",
        "Remarque : Windows n'expose pas les watts par port sur la plupart des portables. Mesurer la vraie puissance USB-C/PD nécessite la télémétrie PD ou un wattmètre USB-C externe.",
        "Nota: Windows no expone los vatios por puerto en la mayoría de portátiles. Medir la potencia real USB-C/PD requiere telemetría PD o un medidor USB-C externo.",
        "Примечание: Windows не показывает ватты по портам на большинстве ноутбуков. Для реальной мощности USB-C/PD нужна телеметрия PD или внешний USB-C-ваттметр.",
    ),
    "usb_device_fallback": ("USB aygıtı", "USB device", "USB-Gerät", "Périphérique USB", "Dispositivo USB", "USB-устройство"),
    "trend_ref_cap": ("Referans kapasite", "Reference capacity", "Referenzkapazität", "Capacité de référence", "Capacidad de referencia", "Эталонная ёмкость"),
    "trend_first_rec": ("İlk kayıt", "First record", "Erster Eintrag", "Premier enregistrement", "Primer registro", "Первая запись"),
    "trend_now_hint": ("Son tam dolu kapasite", "Latest full charge capacity", "Letzte Vollladekapazität", "Dernière capacité pleine charge", "Última capacidad completa", "Последняя ёмкость полного заряда"),
    "trend_wear_hint": ("Referansa göre kayıp", "Loss vs reference", "Verlust ggü. Referenz", "Perte vs référence", "Pérdida vs referencia", "Потеря к ориентиру"),
    "trend_waiting": ("Bekliyor", "Waiting", "Wartet", "En attente", "Esperando", "Ожидание"),
    "trend_collecting": ("Veri birikiyor", "Collecting data", "Daten sammeln sich", "Collecte de données", "Recopilando datos", "Сбор данных"),
    "days": ("gün", "days", "Tage", "jours", "días", "дней"),
    "trend_scanning": ("CSV geçmişi taranıyor", "Scanning CSV history", "CSV-Verlauf wird gelesen", "Analyse de l'historique CSV", "Analizando historial CSV", "Чтение истории CSV"),
    "tab_stats": ("İstatistik", "Statistics", "Statistik", "Statistiques", "Estadísticas", "Статистика"),
    "tab_settings": ("Ayarlar", "Settings", "Einstellungen", "Paramètres", "Ajustes", "Настройки"),
    "stat_consumed": ("Bugün tüketilen", "Consumed today", "Heute verbraucht", "Consommé aujourd'hui", "Consumido hoy", "Потрачено сегодня"),
    "stat_charged": ("Bugün şarj edilen", "Charged today", "Heute geladen", "Chargé aujourd'hui", "Cargado hoy", "Заряжено сегодня"),
    "stat_on_battery": ("Pilde süre", "Time on battery", "Zeit im Akkubetrieb", "Temps sur batterie", "Tiempo con batería", "Время от батареи"),
    "stat_peak": ("Tepe tüketim", "Peak draw", "Spitzenverbrauch", "Consommation max", "Consumo máximo", "Пиковый расход"),
    "stat_last7": ("Son 7 gün", "Last 7 days", "Letzte 7 Tage", "7 derniers jours", "Últimos 7 días", "Последние 7 дней"),
    "stat_today_hint": ("Bugünkü kayıtlardan", "From today's log", "Aus heutigem Protokoll", "Du journal du jour", "Del registro de hoy", "Из журнала за сегодня"),
    "stat_none": ("Henüz veri yok", "No data yet", "Noch keine Daten", "Pas encore de données", "Aún sin datos", "Пока нет данных"),
    "stat_consumption": ("tüketim", "used", "verbraucht", "consommé", "consumido", "расход"),
    "stat_charge_word": ("şarj", "charged", "geladen", "chargé", "cargado", "заряд"),
    "stat_battery_word": ("pilde", "on battery", "im Akkubetrieb", "sur batterie", "con batería", "от батареи"),
    "stat_peak_word": ("tepe", "peak", "Spitze", "max", "pico", "пик"),
    "setting_language": ("Dil", "Language", "Sprache", "Langue", "Idioma", "Язык"),
    "setting_theme": ("Tema", "Theme", "Design", "Thème", "Tema", "Тема"),
    "theme_light": ("Açık", "Light", "Hell", "Clair", "Claro", "Светлая"),
    "theme_dark": ("Koyu", "Dark", "Dunkel", "Sombre", "Oscuro", "Тёмная"),
    "setting_notifications": ("Bildirimler", "Notifications", "Benachrichtigungen", "Notifications", "Notificaciones", "Уведомления"),
    "about_title": ("Hakkında", "About", "Über", "À propos", "Acerca de", "О программе"),
    "about_dev": ("Geliştirici", "Developer", "Entwickler", "Développeur", "Desarrollador", "Разработчик"),
    "setting_limit": ("Şarj limiti uyarısı", "Charge limit alert", "Ladelimit-Hinweis", "Alerte limite de charge", "Alerta de límite de carga", "Оповещение о лимите заряда"),
    "setting_limit_hint": (
        "Pil bu yüzdeye gelince fişi çekmen hatırlatılır; fiş takılı kaldıkça 5 dakikada bir tekrarlanır",
        "Reminds you to unplug at this percentage; repeats every 5 minutes while plugged in",
        "Erinnert beim Erreichen dieses Werts ans Abstecken; wiederholt sich alle 5 Minuten am Netz",
        "Rappelle de débrancher à ce pourcentage ; se répète toutes les 5 minutes une fois branché",
        "Recuerda desenchufar en este porcentaje; se repite cada 5 minutos mientras esté enchufado",
        "Напомнит отключить зарядку на этом проценте; повторяется каждые 5 минут, пока подключено",
    ),
    "notify_limit_title": ("Şarj limiti", "Charge limit", "Ladelimit", "Limite de charge", "Límite de carga", "Лимит заряда"),
    "notify_limit_msg": (
        "Pil %{percent} seviyesinde (limit %{limit}). Pil ömrü için fişi çekebilirsiniz.",
        "Battery at {percent}% (limit {limit}%). Unplug to protect battery health.",
        "Akku bei {percent} % (Limit {limit} %). Zum Schutz des Akkus abstecken.",
        "Batterie à {percent} % (limite {limit} %). Débranchez pour préserver la batterie.",
        "Batería al {percent} % (límite {limit} %). Desenchufe para cuidar la batería.",
        "Заряд {percent} % (лимит {limit} %). Отключите зарядку для здоровья батареи.",
    ),
    "tray_show": ("Göster", "Show", "Anzeigen", "Afficher", "Mostrar", "Показать"),
    "tray_quit": ("Çıkış", "Quit", "Beenden", "Quitter", "Salir", "Выход"),
    "tray_hidden_msg": (
        "Arka planda çalışmaya ve kayıt tutmaya devam ediyor. Tepsi simgesine tıklayarak açabilirsiniz.",
        "Still running and logging in the background. Click the tray icon to reopen.",
        "Läuft und protokolliert im Hintergrund weiter. Klicken Sie auf das Tray-Symbol, um es wieder zu öffnen.",
        "Continue de fonctionner et d'enregistrer en arrière-plan. Cliquez sur l'icône de la barre pour rouvrir.",
        "Sigue funcionando y registrando en segundo plano. Haga clic en el icono de la bandeja para reabrir.",
        "Продолжает работать и вести запись в фоне. Нажмите на значок в трее, чтобы открыть.",
    ),
    "notify_full_title": ("Pil doldu", "Battery full", "Akku voll", "Batterie pleine", "Batería llena", "Батарея заряжена"),
    "notify_full_msg": (
        "Pil %100 seviyesine ulaştı. Şarj cihazını çıkarabilirsiniz.",
        "Battery reached 100%. You can unplug the charger.",
        "Der Akku hat 100 % erreicht. Sie können das Ladegerät abziehen.",
        "La batterie a atteint 100 %. Vous pouvez débrancher le chargeur.",
        "La batería llegó al 100 %. Puede desenchufar el cargador.",
        "Батарея заряжена до 100 %. Можно отключить зарядное устройство.",
    ),
    "notify_low_title": ("Pil düşük", "Battery low", "Akku schwach", "Batterie faible", "Batería baja", "Батарея разряжена"),
    "notify_low_msg": (
        "Pil %{percent} seviyesinde. Şarj cihazını takmayı düşünün.",
        "Battery at {percent}%. Consider plugging in.",
        "Akku bei {percent} %. Bitte Ladegerät anschließen.",
        "Batterie à {percent} %. Pensez à brancher le chargeur.",
        "Batería al {percent} %. Considere enchufar el cargador.",
        "Заряд {percent} %. Подключите зарядное устройство.",
    ),
    "err_ps": ("PowerShell çalıştırılamadı", "Could not run PowerShell", "PowerShell konnte nicht gestartet werden", "Impossible de lancer PowerShell", "No se pudo ejecutar PowerShell", "Не удалось запустить PowerShell"),
    "err_wmi": ("WMI verisi okunamadı.", "Could not read WMI data.", "WMI-Daten nicht lesbar.", "Impossible de lire les données WMI.", "No se pudieron leer datos WMI.", "Не удалось прочитать данные WMI."),
    "err_parse": ("WMI cevabı okunamadı.", "Could not parse WMI response.", "WMI-Antwort nicht lesbar.", "Réponse WMI illisible.", "No se pudo analizar la respuesta WMI.", "Не удалось разобрать ответ WMI."),
    "err_nobatt": (
        "Pil algılanamadı. Masaüstü PC veya uyumsuz sürücü olabilir.",
        "No battery detected. This may be a desktop PC or an incompatible driver.",
        "Kein Akku erkannt. Möglicherweise Desktop-PC oder inkompatibler Treiber.",
        "Aucune batterie détectée. PC de bureau ou pilote incompatible possible.",
        "No se detectó batería. Puede ser un PC de escritorio o un controlador incompatible.",
        "Батарея не обнаружена. Возможно, это настольный ПК или несовместимый драйвер.",
    ),
    "bstat_1": ("deşarj oluyor", "discharging", "entlädt", "en décharge", "descargando", "разряжается"),
    "bstat_2": ("AC gücü / şarjda", "on AC power / charging", "am Netz / lädt", "sur secteur / en charge", "con corriente / cargando", "от сети / заряжается"),
    "bstat_3": ("tam dolu", "fully charged", "voll geladen", "complètement chargée", "carga completa", "полностью заряжена"),
    "bstat_4": ("düşük", "low", "schwach", "faible", "baja", "низкий"),
    "bstat_5": ("kritik", "critical", "kritisch", "critique", "crítica", "критический"),
    "bstat_6": ("şarj oluyor", "charging", "lädt", "en charge", "cargando", "заряжается"),
    "bstat_7": ("şarj oluyor ve yüksek", "charging, high", "lädt, hoch", "en charge, élevée", "cargando, alta", "заряжается, высокий"),
    "bstat_8": ("şarj oluyor ve düşük", "charging, low", "lädt, schwach", "en charge, faible", "cargando, baja", "заряжается, низкий"),
    "bstat_9": ("şarj oluyor ve kritik", "charging, critical", "lädt, kritisch", "en charge, critique", "cargando, crítica", "заряжается, критический"),
    "bstat_10": ("tanımlanmadı", "undefined", "undefiniert", "indéfini", "indefinido", "не определено"),
    "bstat_11": ("kısmen şarjlı", "partially charged", "teilweise geladen", "partiellement chargée", "parcialmente cargada", "частично заряжена"),
}

_language = "tr"
_lang_index = 0


def T(key: str) -> str:
    entry = TEXTS.get(key)
    if entry is None:
        return key
    return entry[_lang_index]


def set_language(lang: str):
    global _language, _lang_index
    _language = lang if lang in LANG_ORDER else "tr"
    _lang_index = LANG_ORDER.index(_language)


def upper_text(text: str) -> str:
    # Turkcede i -> İ
    if _language == "tr":
        return text.replace("i", "İ").upper()
    return text.upper()


THEMES = {
    "light": {
        "bg": "#eef1f4",
        "header_bg": "#252b33",
        "header_fg": "#ffffff",
        "card_bg": "#ffffff",
        "card_title": "#5b6870",
        "card_value": "#132831",
        "card_hint": "#6d7a82",
        "body_fg": "#24343b",
        "good": "#15803d",
        "warn": "#b45309",
        "bad": "#b91c1c",
        "axis": "#dbe3e8",
        "gridline": "#c7d2d8",
        "chart_label": "#8a969c",
        "chart_pos": "#2563eb",
        "chart_neg": "#d97706",
    },
    "dark": {
        "bg": "#12161b",
        "header_bg": "#191f26",
        "header_fg": "#e8edf2",
        "card_bg": "#1c242b",
        "card_title": "#8fa0aa",
        "card_value": "#ecf2f5",
        "card_hint": "#7f8f99",
        "body_fg": "#c2cdd4",
        "good": "#34d399",
        "warn": "#fbbf24",
        "bad": "#f87171",
        "axis": "#2b353d",
        "gridline": "#39454e",
        "chart_label": "#7f8f99",
        "chart_pos": "#60a5fa",
        "chart_neg": "#fb923c",
    },
}

_theme = "light"


def theme(key: str) -> str:
    return THEMES[_theme][key]


def set_theme(name: str):
    global _theme
    _theme = name if name in THEMES else "light"


def detect_theme() -> str:
    name = load_config().get("theme")
    return name if name in THEMES else "light"


def load_config() -> dict:
    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}


def save_config(config: dict):
    try:
        with CONFIG_FILE.open("w", encoding="utf-8") as file:
            json.dump(config, file, ensure_ascii=False, indent=2)
    except OSError:
        pass


def detect_language() -> str:
    lang = load_config().get("language")
    if lang in LANG_ORDER:
        return lang
    try:
        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
        return {0x1F: "tr", 0x07: "de", 0x0C: "fr", 0x0A: "es", 0x19: "ru"}.get(langid, "en")
    except OSError:
        return "tr"


@dataclass
class BatteryReading:
    timestamp: datetime
    online: bool | None = None
    charging: bool | None = None
    discharging: bool | None = None
    percent: int | None = None
    voltage_mv: int | None = None
    charge_rate_mw: int | None = None
    discharge_rate_mw: int | None = None
    remaining_mwh: int | None = None
    full_charged_capacity_mwh: int | None = None
    design_capacity_mwh: int | None = None
    report_baseline_mwh: int | None = None
    report_first_capacity_mwh: int | None = None
    report_sample_count: int | None = None
    report_baseline_source: str | None = None
    cycle_count: int | None = None
    design_voltage_mv: int | None = None
    battery_name: str | None = None
    manufacturer: str | None = None
    model: str | None = None
    sku: str | None = None
    usb_device_count: int | None = None
    usb_hub_count: int | None = None
    usb_controller_count: int | None = None
    usb_device_names: list[str] | None = None
    status_text: str | None = None
    error: str | None = None
    is_fast: bool = False

    @property
    def voltage_v(self) -> float | None:
        voltage = self.voltage_mv or self.design_voltage_mv
        if not voltage or voltage <= 0:
            return None
        return voltage / 1000

    @property
    def power_w(self) -> float | None:
        rate = clean_rate(self.charge_rate_mw)
        if rate is None and self.discharging:
            rate = clean_rate(self.discharge_rate_mw)
            if rate is not None:
                rate = -rate
        if rate is None:
            return None
        return rate / 1000

    @property
    def current_a(self) -> float | None:
        watts = self.power_w
        volts = self.voltage_v
        if watts is None or volts in (None, 0):
            return None
        return watts / volts


def clean_rate(value: int | None) -> int | None:
    if value in (None, POWER_UNAVAILABLE):
        return None
    if value < 0:
        return None
    return value


def ps_quote(script: str) -> list[str]:
    return [
        "powershell",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        "$OutputEncoding = [System.Text.UTF8Encoding]::new(); [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new(); " + script,
    ]


def first_item(value):
    if isinstance(value, list):
        return value[0] if value else {}
    return value or {}


class _SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", ctypes.c_ubyte),
        ("BatteryFlag", ctypes.c_ubyte),
        ("BatteryLifePercent", ctypes.c_ubyte),
        ("SystemStatusFlag", ctypes.c_ubyte),
        ("BatteryLifeTime", wintypes.DWORD),
        ("BatteryFullLifeTime", wintypes.DWORD),
    ]


def get_fast_status() -> tuple[bool | None, bool | None, int | None]:
    """AC durumu, sarj bayragi ve yuzdeyi Windows API'sinden okur."""
    status = _SYSTEM_POWER_STATUS()
    try:
        if not ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status)):
            return None, None, None
    except OSError:
        return None, None, None
    online = None if status.ACLineStatus == 255 else status.ACLineStatus == 1
    charging = None if status.BatteryFlag == 255 else bool(status.BatteryFlag & 0x08)
    percent = None if status.BatteryLifePercent > 100 else int(status.BatteryLifePercent)
    return online, charging, percent


def get_battery_reading() -> BatteryReading:
    script = r"""
$ErrorActionPreference = 'SilentlyContinue'
$battery = Get-CimInstance -ClassName Win32_Battery | Select-Object -First 1
$status = Get-CimInstance -Namespace root\wmi -ClassName BatteryStatus | Select-Object -First 1
$full = Get-CimInstance -Namespace root\wmi -ClassName BatteryFullChargedCapacity | Select-Object -First 1
$cycles = Get-CimInstance -Namespace root\wmi -ClassName BatteryCycleCount | Select-Object -First 1
$static = Get-CimInstance -Namespace root\wmi -ClassName BatteryStaticData | Select-Object -First 1
$computer = Get-CimInstance -ClassName Win32_ComputerSystem | Select-Object -First 1
$usb = Get-PnpDevice -Class USB -Status OK | Select-Object -First 30 FriendlyName,InstanceId
$payload = [ordered]@{
    Battery = $battery
    Status = $status
    Full = $full
    Cycles = $cycles
    Static = $static
    Computer = $computer
    Usb = $usb
}
$payload | ConvertTo-Json -Depth 4 -Compress
"""
    reading = BatteryReading(timestamp=datetime.now())
    try:
        completed = subprocess.run(
            ps_quote(script),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=8,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except Exception as exc:
        reading.error = f"{T('err_ps')}: {exc}"
        return reading

    if completed.returncode != 0:
        reading.error = completed.stderr.strip() or T("err_wmi")
        return reading

    try:
        payload = json.loads(completed.stdout or "{}")
    except json.JSONDecodeError:
        reading.error = T("err_parse")
        return reading

    battery = first_item(payload.get("Battery"))
    status = first_item(payload.get("Status"))
    full = first_item(payload.get("Full"))
    cycles = first_item(payload.get("Cycles"))
    static = first_item(payload.get("Static"))
    computer = first_item(payload.get("Computer"))
    usb_devices = payload.get("Usb") or []
    if isinstance(usb_devices, dict):
        usb_devices = [usb_devices]

    if not battery and not status:
        reading.error = T("err_nobatt")
        return reading

    reading.online = as_bool(status.get("PowerOnline"))
    reading.charging = as_bool(status.get("Charging"))
    reading.discharging = as_bool(status.get("Discharging"))
    reading.percent = as_int(battery.get("EstimatedChargeRemaining"))
    reading.voltage_mv = as_int(status.get("Voltage"))
    reading.charge_rate_mw = as_int(status.get("ChargeRate"))
    reading.discharge_rate_mw = as_int(status.get("DischargeRate"))
    reading.remaining_mwh = as_int(status.get("RemainingCapacity"))
    reading.full_charged_capacity_mwh = as_int(full.get("FullChargedCapacity"))
    reading.design_capacity_mwh = as_int(static.get("DesignedCapacity")) or as_int(battery.get("DesignCapacity"))
    reading.cycle_count = as_int(cycles.get("CycleCount"))
    reading.design_voltage_mv = as_int(battery.get("DesignVoltage"))
    reading.battery_name = battery.get("Name") or battery.get("Caption")
    reading.manufacturer = computer.get("Manufacturer")
    reading.model = computer.get("Model")
    reading.sku = computer.get("SystemSKUNumber")
    reading.usb_device_names = [
        str(device.get("FriendlyName") or T("usb_device_fallback"))
        for device in usb_devices
        if isinstance(device, dict)
    ]
    reading.usb_device_count = len(reading.usb_device_names)
    reading.usb_hub_count = sum(1 for name in reading.usb_device_names if "hub" in name.lower() or "kök" in name.lower() or "root" in name.lower())
    reading.usb_controller_count = sum(1 for name in reading.usb_device_names if "controller" in name.lower() or "denetleyici" in name.lower())
    reading.status_text = battery_status_text(as_int(battery.get("BatteryStatus")))
    update_own_report(reading)
    return reading


def load_own_report() -> dict:
    if not REPORT_FILE.exists():
        return {}
    try:
        with REPORT_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}


def save_own_report(report: dict):
    try:
        with REPORT_FILE.open("w", encoding="utf-8") as file:
            json.dump(report, file, ensure_ascii=False, indent=2)
    except OSError:
        pass


_report_cache: dict | None = None
_report_last_save = 0.0
_REPORT_VOLATILE_KEYS = {"sample_count", "updated_at"}


def update_own_report(reading: BatteryReading):
    global _report_cache, _report_last_save
    if _report_cache is None:
        _report_cache = load_own_report()
    report = _report_cache
    before = {key: value for key, value in report.items() if key not in _REPORT_VOLATILE_KEYS}
    capacity = reading.full_charged_capacity_mwh
    now = reading.timestamp.isoformat(timespec="seconds")

    if not report.get("windows_initial_capacity_mwh"):
        windows_initial = get_windows_initial_capacity_mwh()
        if windows_initial:
            report["windows_initial_capacity_mwh"] = windows_initial
            report["windows_initial_captured_at"] = now

    if capacity:
        report.setdefault("created_at", now)
        report.setdefault("first_full_capacity_mwh", capacity)
        report["latest_full_capacity_mwh"] = capacity
        report["max_observed_full_capacity_mwh"] = max(
            capacity,
            as_int(report.get("max_observed_full_capacity_mwh")) or capacity,
        )
        report["sample_count"] = (as_int(report.get("sample_count")) or 0) + 1
        report["updated_at"] = now

    if reading.cycle_count is not None:
        report["latest_cycle_count"] = reading.cycle_count
    if reading.design_capacity_mwh is not None:
        report["wmi_design_capacity_mwh"] = reading.design_capacity_mwh

    after = {key: value for key, value in report.items() if key not in _REPORT_VOLATILE_KEYS}
    if after != before or time.monotonic() - _report_last_save >= 60:
        save_own_report(report)
        _report_last_save = time.monotonic()
    windows_initial = as_int(report.get("windows_initial_capacity_mwh"))
    own_max = as_int(report.get("max_observed_full_capacity_mwh"))
    reading.report_baseline_mwh = max(value for value in (windows_initial, own_max) if value) if (windows_initial or own_max) else None
    reading.report_baseline_source = "Windows ilk referans" if windows_initial and reading.report_baseline_mwh == windows_initial else "Kendi maksimum"
    reading.report_first_capacity_mwh = as_int(report.get("first_full_capacity_mwh"))
    reading.report_sample_count = as_int(report.get("sample_count"))


def get_windows_initial_capacity_mwh() -> int | None:
    report_path = Path(tempfile.gettempdir()) / "voltguard-initial-battery-report.xml"
    try:
        completed = subprocess.run(
            ps_quote(f'powercfg /batteryreport /xml /output "{report_path}"'),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=12,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if completed.returncode != 0 or not report_path.exists():
            return None
        root = ElementTree.parse(report_path).getroot()
        namespace = {"b": "http://schemas.microsoft.com/battery/2012"}
        candidates = []
        battery = root.find(".//b:Batteries/b:Battery", namespace)
        if battery is not None:
            candidates.extend(
                value
                for value in (
                    xml_int(battery.findtext("b:DesignCapacity", namespaces=namespace)),
                    xml_int(battery.findtext("b:FullChargeCapacity", namespaces=namespace)),
                )
                if value
            )
        for entry in root.findall(".//b:History/b:HistoryEntry", namespace):
            candidates.extend(
                value
                for value in (
                    xml_int(entry.get("DesignCapacity")),
                    xml_int(entry.get("FullChargeCapacity")),
                )
                if value
            )
        return max(candidates) if candidates else None
    except Exception:
        return None
    finally:
        try:
            report_path.unlink(missing_ok=True)
        except OSError:
            pass


def xml_int(value: str | None) -> int | None:
    if value is None:
        return None
    return as_int(value.strip())


def as_int(value) -> int | None:
    try:
        if value is None:
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def as_bool(value) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    return str(value).lower() in {"true", "1", "yes"}


def battery_status_text(code: int | None) -> str | None:
    key = f"bstat_{code}"
    return T(key) if key in TEXTS else None


def fmt_number(value: float | None, unit: str, digits: int = 1) -> str:
    if value is None or not math.isfinite(value):
        return T("unsupported")
    return f"{value:.{digits}f} {unit}"


def lookup_internet_battery_spec(manufacturer: str | None, model: str | None, sku: str | None) -> dict[str, str | float | None]:
    queries = []
    if sku:
        queries.append(" ".join(part for part in (manufacturer, sku, "battery Wh") if part))
    if model:
        queries.append(" ".join(part for part in (manufacturer, model, "battery capacity Wh") if part))
        simplified = re.sub(r"\s+\d+-[A-Za-z0-9]+", "", model).strip()
        if simplified and simplified != model:
            queries.append(" ".join(part for part in (manufacturer, simplified, "battery Wh") if part))
    queries.append(" ".join(part for part in (manufacturer, model, sku, "battery capacity Wh") if part))
    queries = [query for index, query in enumerate(queries) if query.strip() and query not in queries[:index]]

    if not queries:
        return {"status": "no_model", "capacity_wh": None, "query": ""}

    last_error = ""
    for terms in queries:
        query = urllib.parse.urlencode(
            {
                "q": terms,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1",
            }
        )
        url = f"https://api.duckduckgo.com/?{query}"
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 VoltGuard/1.0"},
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                payload = json.loads(response.read(250000).decode("utf-8", errors="ignore") or "{}")
        except Exception as exc:
            last_error = str(exc)
            continue

        text = duckduckgo_payload_text(payload)
        values = []
        for match in re.finditer(r"(?<!\d)(\d{2,3}(?:[.,]\d+)?)\s*(?:wh|whr|watt\s*hour)", text, re.IGNORECASE):
            value = float(match.group(1).replace(",", "."))
            if 20 <= value <= 150:
                values.append(value)

        if values:
            return {"status": "free_api", "capacity_wh": max(values), "query": terms}

    status = "offline" if last_error else "not_found"
    return {"status": status, "capacity_wh": None, "query": queries[0]}


def duckduckgo_payload_text(payload: dict) -> str:
    parts = [
        str(payload.get("AbstractText") or ""),
        str(payload.get("Heading") or ""),
    ]
    for topic in payload.get("RelatedTopics") or []:
        if isinstance(topic, dict):
            parts.append(str(topic.get("Text") or ""))
            for nested in topic.get("Topics") or []:
                if isinstance(nested, dict):
                    parts.append(str(nested.get("Text") or ""))
    return html.unescape(" ".join(parts))


def estimated_power_from_capacity(history: list[BatteryReading]) -> float | None:
    samples = [
        r
        for r in history[-60:]
        if r.remaining_mwh is not None and r.error is None and not r.is_fast
    ]
    if len(samples) < 2:
        return None

    latest = samples[-1]
    for older in reversed(samples[:-1]):
        delta_mwh = latest.remaining_mwh - older.remaining_mwh
        delta_hours = (latest.timestamp - older.timestamp).total_seconds() / 3600
        if delta_hours <= 0:
            continue
        if abs(delta_mwh) >= 5:
            return delta_mwh / delta_hours / 1000
    return None


def battery_is_full(reading: BatteryReading) -> bool:
    if reading.percent is not None and reading.percent >= 100:
        return True
    if reading.remaining_mwh and reading.full_charged_capacity_mwh:
        return reading.remaining_mwh >= reading.full_charged_capacity_mwh
    return False


def display_power(reading: BatteryReading, history: list[BatteryReading]) -> tuple[float | None, bool]:
    measured = reading.power_w
    if measured not in (None, 0):
        return measured, False
    estimated = estimated_power_from_capacity(history)
    if estimated is not None:
        return estimated, True
    if measured == 0 and not (reading.charging or reading.online):
        return 0, False
    # pil dolu + prizde: gercekten 0 W
    if reading.online and not reading.charging and battery_is_full(reading):
        return 0, False
    return None, False


def display_current(power_w: float | None, reading: BatteryReading) -> float | None:
    volts = reading.voltage_v
    if power_w is None or volts in (None, 0):
        return None
    return power_w / volts


def capacity_percent(reading: BatteryReading) -> float | None:
    if not reading.remaining_mwh or not reading.full_charged_capacity_mwh:
        return None
    if reading.full_charged_capacity_mwh <= 0:
        return None
    return reading.remaining_mwh / reading.full_charged_capacity_mwh * 100


def format_duration(hours: float) -> str:
    if hours <= 0 or not math.isfinite(hours):
        return T("calculating")
    minutes = round(hours * 60)
    if minutes < 1:
        return f"<1 {T('min')}"
    return f"{minutes // 60} {T('hr')} {minutes % 60} {T('min')}" if minutes >= 60 else f"{minutes} {T('min')}"


def eta_to_full(reading: BatteryReading, power_w: float | None) -> str:
    if battery_is_full(reading):
        return T("full")
    if power_w is None or power_w <= 0:
        return T("calculating")
    if not reading.remaining_mwh or not reading.full_charged_capacity_mwh:
        return T("no_capacity")
    missing_wh = (reading.full_charged_capacity_mwh - reading.remaining_mwh) / 1000
    return format_duration(missing_wh / power_w)


def eta_to_empty(reading: BatteryReading, power_w: float | None) -> str:
    if power_w is None or power_w >= 0:
        return T("calculating")
    if not reading.remaining_mwh:
        return T("no_capacity")
    return format_duration(reading.remaining_mwh / 1000 / abs(power_w))


def capacity_hint(reading: BatteryReading) -> str:
    full = reading.full_charged_capacity_mwh
    if full:
        return f"{T('full_capacity')}: {full / 1000:.2f} Wh"
    return T("full_capacity_missing")


def battery_health_percent(reading: BatteryReading) -> float | None:
    baseline = health_baseline_mwh(reading)
    if not reading.full_charged_capacity_mwh or not baseline:
        return None
    if baseline <= 0:
        return None
    return reading.full_charged_capacity_mwh / baseline * 100


def health_baseline_mwh(reading: BatteryReading) -> int | None:
    return reading.report_baseline_mwh or reading.design_capacity_mwh


def health_label(reading: BatteryReading) -> str:
    health = battery_health_percent(reading)
    if health is None:
        return T("unsupported")
    if reading.report_baseline_source != "Windows ilk referans" and reading.report_sample_count is not None and reading.report_sample_count < 20:
        return T("new_report")
    return f"%{health:.0f}"


def health_hint(reading: BatteryReading) -> str:
    health = battery_health_percent(reading)
    if health is None:
        return T("health_waiting")
    baseline = health_baseline_mwh(reading)
    if reading.report_baseline_source == "Windows ilk referans":
        return f"{T('src_windows_initial')}: {baseline / 1000:.2f} Wh"
    if reading.report_sample_count is not None and reading.report_sample_count < 20:
        return f"{T('own_started')}: {baseline / 1000:.2f} Wh"
    if baseline:
        return f"{T('own_max_hint')}: {baseline / 1000:.2f} Wh"
    if health >= 90:
        return T("health_good")
    if health >= 75:
        return T("health_normal")
    return T("health_high")


def load_power_history() -> list[tuple[datetime, float]]:
    """Son guc olcumlerini CSV'den yukler."""
    rows: list[tuple[datetime, float]] = []
    if not LOG_FILE.exists():
        return rows
    try:
        with LOG_FILE.open("r", encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                stamp = (row.get("timestamp") or "").strip()
                power = (row.get("power_w") or "").strip()
                if not stamp or not power:
                    continue
                try:
                    rows.append((datetime.fromisoformat(stamp), float(power)))
                except ValueError:
                    continue
    except OSError:
        pass
    return rows[-CHART_POINTS:]


def load_csv_history() -> tuple[list[tuple[datetime, float]], list[tuple[datetime, float]], dict]:
    """CSV'lerden guc gecmisi, gunluk kapasite ve istatistikleri okur (son 7 gun)."""
    power: list[tuple[datetime, float]] = []
    rows: list[tuple[datetime, float | None, str]] = []
    daily: dict[str, tuple[str, float]] = {}
    week_ago = datetime.now() - timedelta(days=7)
    for path in sorted(APP_DIR.glob("olcumler*.csv")):
        try:
            with path.open("r", encoding="utf-8", newline="") as file:
                for row in csv.DictReader(file):
                    stamp_text = (row.get("timestamp") or "").strip()
                    if len(stamp_text) < 10:
                        continue
                    capacity = (row.get("full_capacity_wh") or "").strip()
                    if capacity:
                        try:
                            daily[stamp_text[:10]] = (stamp_text, float(capacity))
                        except ValueError:
                            pass
                    try:
                        stamp = datetime.fromisoformat(stamp_text)
                    except ValueError:
                        continue
                    if stamp < week_ago:
                        continue
                    power_text = (row.get("power_w") or "").strip()
                    power_value = None
                    if power_text:
                        try:
                            power_value = float(power_text)
                            power.append((stamp, power_value))
                        except ValueError:
                            power_value = None
                    rows.append((stamp, power_value, (row.get("state") or "").strip()))
        except OSError:
            continue
    power.sort(key=lambda item: item[0])
    rows.sort(key=lambda item: item[0])
    capacity_points = []
    for _, (stamp_text, capacity) in sorted(daily.items()):
        try:
            capacity_points.append((datetime.fromisoformat(stamp_text), capacity))
        except ValueError:
            continue
    return power, capacity_points, compute_daily_stats(rows)


def compute_daily_stats(rows: list[tuple[datetime, float | None, str]]) -> dict:
    """Gun bazinda enerji ve sure toplamlari."""
    stats: dict = {}
    for previous, current in zip(rows, rows[1:]):
        seconds = (current[0] - previous[0]).total_seconds()
        if seconds <= 0 or seconds > 120:
            continue
        day = previous[0].date()
        entry = stats.setdefault(day, {"consumed_wh": 0.0, "charged_wh": 0.0, "peak_w": 0.0, "battery_s": 0.0, "plugged_s": 0.0})
        if previous[2] == "Pil":
            entry["battery_s"] += seconds
        elif previous[2] in ("Sarj", "AC"):
            entry["plugged_s"] += seconds
        power_value = previous[1]
        if power_value is None:
            continue
        energy_wh = abs(power_value) * seconds / 3600
        if power_value < 0:
            entry["consumed_wh"] += energy_wh
            entry["peak_w"] = max(entry["peak_w"], -power_value)
        elif power_value > 0:
            entry["charged_wh"] += energy_wh
    return stats


def downsample_points(points: list[tuple[datetime, float]], limit: int) -> list[tuple[datetime, float]]:
    """Nokta sayisini kova ortalamasiyla azaltir."""
    if len(points) <= limit:
        return points
    bucket_size = math.ceil(len(points) / limit)
    reduced = []
    for start in range(0, len(points), bucket_size):
        chunk = points[start:start + bucket_size]
        average = sum(value for _, value in chunk) / len(chunk)
        reduced.append((chunk[len(chunk) // 2][0], average))
    return reduced


LOG_COLUMNS = [
    "timestamp",
    "state",
    "percent",
    "voltage_v",
    "power_w",
    "power_estimated",
    "current_a",
    "remaining_wh",
    "full_capacity_wh",
    "design_capacity_wh",
    "own_report_baseline_wh",
    "baseline_source",
    "battery_health_percent",
    "cycle_count",
]


def ensure_log_file():
    if LOG_FILE.exists():
        try:
            with LOG_FILE.open("r", encoding="utf-8") as file:
                first_line = file.readline()
            existing_header = next(csv.reader([first_line]), [])
        except OSError:
            existing_header = []
        if existing_header == LOG_COLUMNS:
            return
        # baslik degismis, eski dosyayi yedekle
        backup = LOG_FILE.with_name(f"olcumler_eski_{datetime.now():%Y%m%d_%H%M%S}.csv")
        try:
            LOG_FILE.rename(backup)
        except OSError:
            return
    with LOG_FILE.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerow(LOG_COLUMNS)


def count_log_rows() -> int:
    if not LOG_FILE.exists():
        return 0
    try:
        with LOG_FILE.open("r", encoding="utf-8") as file:
            return max(sum(1 for _ in file) - 1, 0)
    except OSError:
        return 0


def append_log(reading: BatteryReading, power_w: float | None, is_estimated: bool, current_a: float | None):
    ensure_log_file()
    with LOG_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                reading.timestamp.isoformat(timespec="seconds"),
                state_label(reading),
                reading.percent,
                round(reading.voltage_v, 3) if reading.voltage_v is not None else "",
                round(power_w, 3) if power_w is not None else "",
                int(is_estimated),
                round(current_a, 3) if current_a is not None else "",
                round(reading.remaining_mwh / 1000, 3) if reading.remaining_mwh else "",
                round(reading.full_charged_capacity_mwh / 1000, 3) if reading.full_charged_capacity_mwh else "",
                round(reading.design_capacity_mwh / 1000, 3) if reading.design_capacity_mwh else "",
                round(reading.report_baseline_mwh / 1000, 3) if reading.report_baseline_mwh else "",
                reading.report_baseline_source or "",
                round(battery_health_percent(reading), 1) if battery_health_percent(reading) is not None else "",
                reading.cycle_count if reading.cycle_count is not None else "",
            ]
        )


def enable_dpi_awareness() -> float:
    """DPI farkindaligini acar, ekran olcek carpanini dondurur."""
    if sys.platform != "win32":
        return 1.0
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            return 1.0
    try:
        return ctypes.windll.user32.GetDpiForSystem() / 96
    except Exception:
        try:
            return ctypes.windll.shcore.GetScaleFactorForDevice(0) / 100
        except Exception:
            return 1.0


_WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)


class _WNDCLASSW(ctypes.Structure):
    _fields_ = [
        ("style", wintypes.UINT),
        ("lpfnWndProc", _WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", ctypes.c_void_p),
        ("hbrBackground", ctypes.c_void_p),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
    ]


class _NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
        ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD),
        ("szInfo", wintypes.WCHAR * 256),
        ("uTimeoutOrVersion", wintypes.UINT),
        ("szInfoTitle", wintypes.WCHAR * 64),
        ("dwInfoFlags", wintypes.DWORD),
        ("guidItem", ctypes.c_byte * 16),
        ("hBalloonIcon", wintypes.HICON),
    ]


class _ICONINFO(ctypes.Structure):
    _fields_ = [
        ("fIcon", wintypes.BOOL),
        ("xHotspot", wintypes.DWORD),
        ("yHotspot", wintypes.DWORD),
        ("hbmMask", wintypes.HBITMAP),
        ("hbmColor", wintypes.HBITMAP),
    ]


class _BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", ctypes.c_long),
        ("biHeight", ctypes.c_long),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", ctypes.c_long),
        ("biYPelsPerMeter", ctypes.c_long),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class _BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", _BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]


# 64-bit handle'lar varsayilan c_int'e sigmiyor; imzalar acikca bildirilmeli
_gdi32 = ctypes.windll.gdi32
_u32 = ctypes.windll.user32
_gdi32.CreateCompatibleDC.restype = ctypes.c_void_p
_gdi32.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
_gdi32.CreateDIBSection.restype = ctypes.c_void_p
_gdi32.CreateDIBSection.argtypes = [ctypes.c_void_p, ctypes.POINTER(_BITMAPINFO), wintypes.UINT, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p, wintypes.DWORD]
_gdi32.SelectObject.restype = ctypes.c_void_p
_gdi32.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
_gdi32.DeleteObject.argtypes = [ctypes.c_void_p]
_gdi32.DeleteDC.argtypes = [ctypes.c_void_p]
_gdi32.CreateSolidBrush.restype = ctypes.c_void_p
_gdi32.CreateSolidBrush.argtypes = [wintypes.COLORREF]
_gdi32.SetBkMode.argtypes = [ctypes.c_void_p, ctypes.c_int]
_gdi32.SetTextColor.argtypes = [ctypes.c_void_p, wintypes.COLORREF]
_gdi32.CreateFontW.restype = ctypes.c_void_p
_gdi32.CreateFontW.argtypes = [ctypes.c_int] * 13 + [wintypes.LPCWSTR]
_gdi32.CreateBitmap.restype = ctypes.c_void_p
_gdi32.CreateBitmap.argtypes = [ctypes.c_int, ctypes.c_int, wintypes.UINT, wintypes.UINT, ctypes.c_void_p]
_u32.GetDC.restype = ctypes.c_void_p
_u32.GetDC.argtypes = [ctypes.c_void_p]
_u32.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
_u32.FillRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT), ctypes.c_void_p]
_u32.DrawTextW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.RECT), wintypes.UINT]
_u32.CreateIconIndirect.restype = wintypes.HICON
_u32.CreateIconIndirect.argtypes = [ctypes.POINTER(_ICONINFO)]
_u32.DestroyIcon.argtypes = [ctypes.c_void_p]
_u32.LoadIconW.restype = ctypes.c_void_p
_u32.CreateWindowExW.restype = wintypes.HWND
_u32.CreateWindowExW.argtypes = [
    wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
]
_u32.DefWindowProcW.restype = ctypes.c_ssize_t
_u32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
_u32.PostMessageW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
_u32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
_u32.CreatePopupMenu.restype = ctypes.c_void_p
_u32.AppendMenuW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, wintypes.LPCWSTR]
_u32.TrackPopupMenu.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
_u32.DestroyMenu.argtypes = [ctypes.c_void_p]
ctypes.windll.kernel32.GetModuleHandleW.restype = ctypes.c_void_p


def create_text_icon(text: str, background_colorref: int):
    """Uzerinde metin yazan 32x32 tepsi simgesi uretir."""
    gdi32 = _gdi32
    user32 = _u32
    size = 32
    screen_dc = user32.GetDC(None)
    mem_dc = gdi32.CreateCompatibleDC(screen_dc)
    info = _BITMAPINFO()
    info.bmiHeader.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
    info.bmiHeader.biWidth = size
    info.bmiHeader.biHeight = -size  # negatif: ustten alta piksel sirasi
    info.bmiHeader.biPlanes = 1
    info.bmiHeader.biBitCount = 32
    bits = ctypes.c_void_p()
    bitmap = gdi32.CreateDIBSection(mem_dc, ctypes.byref(info), 0, ctypes.byref(bits), None, 0)
    if not bitmap:
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(None, screen_dc)
        return None
    try:
        old_bitmap = gdi32.SelectObject(mem_dc, bitmap)
        rect = wintypes.RECT(0, 0, size, size)
        brush = gdi32.CreateSolidBrush(background_colorref)
        user32.FillRect(mem_dc, ctypes.byref(rect), brush)
        gdi32.DeleteObject(brush)
        gdi32.SetBkMode(mem_dc, 1)  # TRANSPARENT
        gdi32.SetTextColor(mem_dc, 0x00FFFFFF)
        font_height = -15 if len(text) >= 3 else -20
        font = gdi32.CreateFontW(font_height, 0, 0, 0, 700, 0, 0, 0, 0, 0, 0, 4, 0, "Segoe UI")
        old_font = gdi32.SelectObject(mem_dc, font)
        user32.DrawTextW(mem_dc, text, -1, ctypes.byref(rect), 0x0001 | 0x0004 | 0x0020)  # CENTER|VCENTER|SINGLELINE
        gdi32.SelectObject(mem_dc, old_font)
        gdi32.DeleteObject(font)
        gdi32.SelectObject(mem_dc, old_bitmap)
        # alfa kanalini opak yap
        if bits.value:
            buffer = (ctypes.c_ubyte * (size * size * 4)).from_address(bits.value)
            for index in range(3, size * size * 4, 4):
                buffer[index] = 0xFF
        mask = gdi32.CreateBitmap(size, size, 1, 1, None)
        icon_info = _ICONINFO(True, 0, 0, mask, bitmap)
        hicon = user32.CreateIconIndirect(ctypes.byref(icon_info))
        gdi32.DeleteObject(mask)
        return hicon or None
    finally:
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(None, screen_dc)


class TrayIcon:
    """Win32 sistem tepsisi simgesi ve balon bildirimleri."""

    _WM_TRAY = 0x8001  # WM_APP + 1
    _NIF_MESSAGE, _NIF_ICON, _NIF_TIP, _NIF_INFO = 0x1, 0x2, 0x4, 0x10
    _NIM_ADD, _NIM_MODIFY, _NIM_DELETE = 0, 1, 2

    def __init__(self, tooltip: str, on_show, on_quit):
        self._tooltip = tooltip
        self._on_show = on_show
        self._on_quit = on_quit
        self._hwnd = None
        self._hicon = None
        self._base_icon = None
        self._user32 = ctypes.windll.user32
        self._shell32 = ctypes.windll.shell32
        self._ready = threading.Event()
        threading.Thread(target=self._message_loop, daemon=True).start()
        self._ready.wait(timeout=5)

    @property
    def active(self) -> bool:
        return bool(self._hwnd)

    def set_tooltip(self, text: str):
        if not self.active:
            return
        self._tooltip = text
        try:
            self._shell32.Shell_NotifyIconW(self._NIM_MODIFY, ctypes.byref(self._make_nid(self._NIF_TIP)))
        except OSError:
            pass

    def set_percent_icon(self, percent: int, plugged: bool):
        """Simgeyi pil yuzdesiyle gunceller."""
        if not self.active:
            return
        colorref = 0x00EB6325 if plugged else 0x000953B4  # BGR: mavi / turuncu
        hicon = create_text_icon(str(percent), colorref)
        if not hicon:
            return
        previous = self._hicon
        self._hicon = hicon
        try:
            self._shell32.Shell_NotifyIconW(self._NIM_MODIFY, ctypes.byref(self._make_nid(self._NIF_ICON)))
        except OSError:
            pass
        if previous and previous != self._base_icon:
            try:
                self._user32.DestroyIcon(previous)
            except OSError:
                pass

    def notify(self, title: str, message: str):
        if not self.active:
            return
        try:
            nid = self._make_nid(self._NIF_INFO)
            nid.szInfoTitle = title[:63]
            nid.szInfo = message[:255]
            nid.uTimeoutOrVersion = 10000
            nid.dwInfoFlags = 1  # NIIF_INFO
            self._shell32.Shell_NotifyIconW(self._NIM_MODIFY, ctypes.byref(nid))
        except OSError:
            pass

    def destroy(self):
        if not self.active:
            return
        try:
            self._shell32.Shell_NotifyIconW(self._NIM_DELETE, ctypes.byref(self._make_nid(0)))
            self._user32.PostMessageW(self._hwnd, 0x0010, 0, 0)  # WM_CLOSE
        except OSError:
            pass
        self._hwnd = None

    def _make_nid(self, flags: int) -> _NOTIFYICONDATA:
        nid = _NOTIFYICONDATA()
        nid.cbSize = ctypes.sizeof(_NOTIFYICONDATA)
        nid.hWnd = self._hwnd
        nid.uID = 1
        nid.uFlags = flags
        nid.uCallbackMessage = self._WM_TRAY
        nid.hIcon = self._hicon
        nid.szTip = self._tooltip[:127]
        return nid

    def _load_icon(self):
        self._shell32.ExtractIconW.restype = ctypes.c_void_p
        if getattr(sys, "frozen", False):
            try:
                hicon = self._shell32.ExtractIconW(0, sys.executable, 0)
                if hicon and hicon > 1:
                    return hicon
            except OSError:
                pass
        return self._user32.LoadIconW(None, 32512)  # IDI_APPLICATION

    def _show_menu(self, hwnd):
        user32 = self._user32
        menu = user32.CreatePopupMenu()
        user32.AppendMenuW(menu, 0, 1, T("tray_show"))
        user32.AppendMenuW(menu, 0, 2, T("tray_quit"))
        point = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(point))
        user32.SetForegroundWindow(hwnd)
        command = user32.TrackPopupMenu(menu, 0x0100 | 0x0002, point.x, point.y, 0, hwnd, None)  # TPM_RETURNCMD | TPM_RIGHTBUTTON
        user32.PostMessageW(hwnd, 0, 0, 0)  # WM_NULL
        user32.DestroyMenu(menu)
        if command == 1:
            self._on_show()
        elif command == 2:
            self._on_quit()

    def _message_loop(self):
        user32 = self._user32

        def wnd_proc(hwnd, msg, wparam, lparam):
            if msg == self._WM_TRAY:
                event = lparam & 0xFFFF
                if event in (0x0202, 0x0203):  # sol tik / cift tik
                    self._on_show()
                elif event == 0x0205:  # sag tik
                    self._show_menu(hwnd)
                return 0
            if msg == 0x0002:  # WM_DESTROY
                user32.PostQuitMessage(0)
                return 0
            return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

        try:
            self._wnd_proc_ref = _WNDPROC(wnd_proc)
            hinstance = ctypes.windll.kernel32.GetModuleHandleW(None)
            wc = _WNDCLASSW()
            wc.lpfnWndProc = self._wnd_proc_ref
            wc.hInstance = hinstance
            wc.lpszClassName = "VoltGuardTray"
            if not user32.RegisterClassW(ctypes.byref(wc)):
                return
            hwnd = user32.CreateWindowExW(0, wc.lpszClassName, wc.lpszClassName, 0, 0, 0, 0, 0, None, None, hinstance, None)
            if not hwnd:
                return
            self._hicon = self._load_icon()
            self._base_icon = self._hicon
            self._hwnd = hwnd
            self._shell32.Shell_NotifyIconW(
                self._NIM_ADD,
                ctypes.byref(self._make_nid(self._NIF_MESSAGE | self._NIF_ICON | self._NIF_TIP)),
            )
        except OSError:
            self._hwnd = None
            return
        finally:
            self._ready.set()

        message = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(message))
            user32.DispatchMessageW(ctypes.byref(message))


class BatteryApp(tk.Tk):
    def __init__(self, ui_scale: float = 1.0):
        super().__init__()
        self.title(T("app_title"))
        self.tk.call("tk", "scaling", ui_scale * 96 / 72)
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        width = min(int(1040 * ui_scale), screen_w - 40)
        height = min(int(720 * ui_scale), screen_h - 140)
        x = max((screen_w - width) // 2, 0)
        y = max((screen_h - height) // 2 - 30, 0)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(min(int(900 * ui_scale), width), min(int(640 * ui_scale), height))
        config = load_config()
        self.settings = {
            "notifications_enabled": bool(config.get("notifications_enabled", True)),
            "charge_limit_enabled": bool(config.get("charge_limit_enabled", True)),
            "charge_limit_percent": min(max(as_int(config.get("charge_limit_percent")) or 80, 50), 100),
        }
        self._last_limit_notify = 0.0
        self._tray_icon_key = None
        self.daily_stats: dict = {}
        self.history: list[BatteryReading] = []
        self.full_reading: BatteryReading | None = None
        self.wmi_in_flight = False
        self.last_wmi_time = 0.0
        self.capacity_history: list[tuple[datetime, float]] = []
        self.cards = {}
        self.text_panels = {}
        ensure_log_file()
        self.log_rows = count_log_rows()
        self.power_points = load_power_history()
        self.internet_lookup_started = False
        self.internet_result = {"status": "waiting", "capacity_wh": None, "query": ""}
        self.status_var = tk.StringVar(value="...")
        self.detail_var = tk.StringVar(value="")
        self._build_style()
        self._build_ui()
        self.tray = TrayIcon(
            T("app_title"),
            on_show=lambda: self.after(0, self.show_window),
            on_quit=lambda: self.after(0, self.quit_app),
        )
        self.tray_hint_shown = False
        self.notified_full = False
        self.notified_low = False
        self.protocol("WM_DELETE_WINDOW", self.hide_to_tray if self.tray.active else self.quit_app)
        threading.Thread(target=self._capacity_history_worker, daemon=True).start()
        self.refresh()

    def _build_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        self.configure(bg=theme("bg"))
        style.configure("Root.TFrame", background=theme("bg"))
        style.configure("Header.TFrame", background=theme("header_bg"))
        style.configure("Header.TLabel", background=theme("header_bg"), foreground=theme("header_fg"))
        style.configure("Title.TLabel", font=("Segoe UI", 24, "bold"))
        style.configure("Sub.TLabel", font=("Segoe UI", 10))
        style.configure("Card.TFrame", background=theme("card_bg"), relief="flat")
        style.configure("CardTitle.TLabel", background=theme("card_bg"), foreground=theme("card_title"), font=("Segoe UI", 10))
        style.configure("CardValue.TLabel", background=theme("card_bg"), foreground=theme("card_value"), font=("Segoe UI", 20, "bold"))
        style.configure("CardHint.TLabel", background=theme("card_bg"), foreground=theme("card_hint"), font=("Segoe UI", 9))
        style.configure("MainCardValue.TLabel", background=theme("card_bg"), foreground=theme("card_value"), font=("Segoe UI", 24, "bold"))
        style.configure("Body.TLabel", background=theme("bg"), foreground=theme("body_fg"), font=("Segoe UI", 10))
        style.configure("Good.TLabel", background=theme("bg"), foreground=theme("good"), font=("Segoe UI", 11, "bold"))
        style.configure("Warn.TLabel", background=theme("bg"), foreground=theme("warn"), font=("Segoe UI", 11, "bold"))
        style.configure("Bad.TLabel", background=theme("bg"), foreground=theme("bad"), font=("Segoe UI", 11, "bold"))
        style.configure("TNotebook", background=theme("bg"), borderwidth=0)
        style.configure("TNotebook.Tab", padding=(16, 8), font=("Segoe UI", 10), background=theme("bg"), foreground=theme("body_fg"))
        style.map("TNotebook.Tab", background=[("selected", theme("card_bg"))], foreground=[("selected", theme("card_value"))])
        style.configure("Range.Toolbutton", font=("Segoe UI", 9), padding=(10, 3), background=theme("card_bg"), foreground=theme("body_fg"))
        style.configure("Card.TLabel", background=theme("card_bg"), foreground=theme("body_fg"), font=("Segoe UI", 10))
        style.configure("Card.TCheckbutton", background=theme("card_bg"), foreground=theme("body_fg"), font=("Segoe UI", 10))
        style.map("Card.TCheckbutton", background=[("active", theme("card_bg"))])
        style.configure("Link.TLabel", background=theme("card_bg"), foreground=theme("chart_pos"), font=("Segoe UI", 10, "underline"))

    def _build_ui(self):
        header = ttk.Frame(self, style="Header.TFrame", padding=(24, 16))
        header.pack(fill="x")
        ttk.Label(header, text=T("app_title"), style="Header.TLabel", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(
            header,
            text=T("subtitle"),
            style="Header.TLabel",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))

        body = ttk.Frame(self, style="Root.TFrame", padding=20)
        body.pack(fill="both", expand=True)
        body.columnconfigure((0, 1, 2, 3), weight=1)
        body.rowconfigure(1, weight=1)

        self._add_card(body, T("card_power"), "power", 0, 0, main=True)
        self._add_card(body, T("card_battery"), "percent", 0, 1, main=True)
        self._add_card(body, T("card_eta_full"), "eta", 0, 2, main=True)
        self._add_card(body, T("card_state"), "state", 0, 3, main=True)

        chart_frame = ttk.Frame(body, style="Card.TFrame", padding=16)
        chart_frame.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(14, 0))
        chart_frame.rowconfigure(1, weight=1)
        chart_frame.columnconfigure(0, weight=1)
        ttk.Label(chart_frame, text=T("chart_title"), style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        range_bar = ttk.Frame(chart_frame, style="Card.TFrame")
        range_bar.grid(row=0, column=1, sticky="e")
        previous_range = self.chart_range_hours.get() if hasattr(self, "chart_range_hours") else 1
        self.chart_range_hours = tk.IntVar(value=previous_range)
        for text, hours in ((T("range_1h"), 1), (T("range_24h"), 24), (T("range_week"), 168)):
            ttk.Radiobutton(
                range_bar, text=text, value=hours, variable=self.chart_range_hours,
                style="Range.Toolbutton", command=self.draw_chart,
            ).pack(side="left", padx=(6, 0))
        self.canvas = tk.Canvas(chart_frame, height=160, background=theme("card_bg"), highlightthickness=0)
        self.canvas.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(8, 0))
        self._chart_hits: list[tuple[float, float, datetime, float]] = []
        self.canvas.bind("<Motion>", self._on_chart_hover)
        self.canvas.bind("<Leave>", lambda _event: self.canvas.delete("hover"))

        notebook = ttk.Notebook(body)
        notebook.grid(row=2, column=0, columnspan=4, sticky="ew", pady=(14, 0))

        detail_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        stats_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        trend_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        source_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        ports_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        report_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        settings_page = ttk.Frame(notebook, style="Root.TFrame", padding=(0, 12, 0, 0))
        notebook.add(detail_page, text=T("tab_detail"))
        notebook.add(stats_page, text=T("tab_stats"))
        notebook.add(trend_page, text=T("tab_trend"))
        notebook.add(source_page, text=T("tab_sources"))
        notebook.add(ports_page, text=T("tab_ports"))
        notebook.add(report_page, text=T("tab_report"))
        notebook.add(settings_page, text=T("tab_settings"))

        for page in (detail_page, stats_page, trend_page, source_page, ports_page, report_page, settings_page):
            page.columnconfigure((0, 1, 2, 3), weight=1)

        self._add_card(stats_page, T("stat_consumed"), "stat_consumed", 0, 0)
        self._add_card(stats_page, T("stat_charged"), "stat_charged", 0, 1)
        self._add_card(stats_page, T("stat_on_battery"), "stat_battery_time", 0, 2)
        self._add_card(stats_page, T("stat_peak"), "stat_peak", 0, 3)
        self._add_text_panel(stats_page, T("stat_last7"), "stats_list", 1, 0, 4)

        self._build_settings(settings_page)

        self._add_card(detail_page, T("card_voltage"), "voltage", 0, 0)
        self._add_card(detail_page, T("card_current"), "current", 0, 1)
        self._add_card(detail_page, T("card_capacity"), "capacity", 0, 2)
        self._add_card(detail_page, T("card_health"), "health", 0, 3)

        self._add_card(trend_page, T("trend_first"), "trend_first", 0, 0)
        self._add_card(trend_page, T("trend_now"), "trend_now", 0, 1)
        self._add_card(trend_page, T("trend_wear"), "trend_wear", 0, 2)
        self._add_card(trend_page, T("trend_data"), "trend_data", 0, 3)
        trend_frame = ttk.Frame(trend_page, style="Card.TFrame", padding=16)
        trend_frame.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        trend_frame.columnconfigure(0, weight=1)
        ttk.Label(trend_frame, text=upper_text(T("trend_canvas_title")), style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        self.trend_canvas = tk.Canvas(trend_frame, height=120, background=theme("card_bg"), highlightthickness=0)
        self.trend_canvas.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        self._add_card(source_page, T("card_source"), "source", 0, 0)
        self._add_card(source_page, T("card_windows"), "windows_power", 0, 1)
        self._add_card(source_page, T("card_own"), "own_power", 0, 2)
        self._add_card(source_page, T("card_internet"), "internet", 0, 3)

        self._add_card(ports_page, T("card_usb"), "usb_devices", 0, 0)
        self._add_card(ports_page, T("card_hub"), "usb_hubs", 0, 1)
        self._add_card(ports_page, T("card_controller"), "usb_controllers", 0, 2)
        self._add_card(ports_page, T("card_port_watt"), "port_power", 0, 3)
        self._add_text_panel(ports_page, T("usb_list_title"), "usb_list", 1, 0, 4)

        self._add_card(report_page, T("card_cycles"), "cycles", 0, 0)
        self._add_card(report_page, T("card_log"), "log", 0, 1)
        self._add_card(report_page, T("card_report"), "report", 0, 2)
        self._add_card(report_page, T("card_model"), "model", 0, 3)

        footer = ttk.Frame(body, style="Root.TFrame")
        footer.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        self.status_label = ttk.Label(footer, textvariable=self.status_var, style="Good.TLabel")
        self.status_label.pack(side="left")
        ttk.Label(footer, textvariable=self.detail_var, style="Body.TLabel").pack(side="right")

    def _build_settings(self, page):
        frame = ttk.Frame(page, style="Card.TFrame", padding=20)
        frame.grid(row=0, column=0, columnspan=4, sticky="ew")
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text=T("setting_language"), style="Card.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 12))
        self.language_var = tk.StringVar(value=LANGUAGE_NAMES[_language])
        lang_box = ttk.Combobox(
            frame, textvariable=self.language_var, state="readonly",
            values=[LANGUAGE_NAMES[code] for code in LANG_ORDER], width=12, font=("Segoe UI", 10),
        )
        lang_box.grid(row=0, column=1, sticky="w", padx=(16, 0), pady=(0, 12))
        lang_box.bind("<<ComboboxSelected>>", self._on_language_change)

        ttk.Label(frame, text=T("setting_theme"), style="Card.TLabel").grid(row=1, column=0, sticky="w", pady=(0, 12))
        self.theme_var = tk.StringVar(value=T("theme_dark") if _theme == "dark" else T("theme_light"))
        theme_box = ttk.Combobox(
            frame, textvariable=self.theme_var, state="readonly",
            values=[T("theme_light"), T("theme_dark")], width=12, font=("Segoe UI", 10),
        )
        theme_box.grid(row=1, column=1, sticky="w", padx=(16, 0), pady=(0, 12))
        theme_box.bind("<<ComboboxSelected>>", self._on_theme_change)

        self.notify_var = tk.BooleanVar(value=self.settings["notifications_enabled"])
        ttk.Checkbutton(
            frame, text=T("setting_notifications"), variable=self.notify_var,
            style="Card.TCheckbutton", command=self._on_setting_change,
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 12))

        self.limit_enabled_var = tk.BooleanVar(value=self.settings["charge_limit_enabled"])
        ttk.Checkbutton(
            frame, text=T("setting_limit"), variable=self.limit_enabled_var,
            style="Card.TCheckbutton", command=self._on_setting_change,
        ).grid(row=3, column=0, sticky="w")
        self.limit_percent_var = tk.IntVar(value=self.settings["charge_limit_percent"])
        ttk.Spinbox(
            frame, from_=50, to=100, increment=5, textvariable=self.limit_percent_var,
            width=5, font=("Segoe UI", 10), command=self._on_setting_change,
        ).grid(row=3, column=1, sticky="w", padx=(16, 0))
        ttk.Label(frame, text=T("setting_limit_hint"), style="CardHint.TLabel").grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))

        about = ttk.Frame(page, style="Card.TFrame", padding=20)
        about.grid(row=1, column=0, columnspan=4, sticky="ew", pady=(12, 0))
        about.columnconfigure(0, weight=1)
        ttk.Label(about, text=upper_text(T("about_title")), style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(about, text=f"VoltGuard {APP_VERSION}", style="CardValue.TLabel").grid(row=1, column=0, sticky="w", pady=(8, 2))
        ttk.Label(about, text=f"{T('about_dev')}: Yusuf Tarlak", style="Card.TLabel").grid(row=2, column=0, sticky="w")
        github_link = ttk.Label(about, text=GITHUB_URL.replace("https://", ""), style="Link.TLabel", cursor="hand2")
        github_link.grid(row=3, column=0, sticky="w", pady=(4, 0))
        github_link.bind("<Button-1>", lambda _event: webbrowser.open(GITHUB_URL))

    def _on_setting_change(self):
        try:
            limit = min(max(int(self.limit_percent_var.get()), 50), 100)
        except (tk.TclError, ValueError):
            limit = self.settings["charge_limit_percent"]
        self.settings["notifications_enabled"] = bool(self.notify_var.get())
        self.settings["charge_limit_enabled"] = bool(self.limit_enabled_var.get())
        self.settings["charge_limit_percent"] = limit
        config = load_config()
        config.update(self.settings)
        save_config(config)

    def _on_theme_change(self, _event=None):
        selected = self.theme_var.get()
        name = "dark" if selected == T("theme_dark") else "light"
        if name == _theme:
            return
        set_theme(name)
        config = load_config()
        config["theme"] = name
        save_config(config)
        self.rebuild_ui()

    def _add_card(self, parent, title: str, key: str, row: int, column: int, main: bool = False):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=16)
        frame.grid(row=row, column=column, sticky="nsew", padx=(0 if column == 0 else 12, 0), pady=(0 if row == 0 else 12, 0))
        frame.columnconfigure(0, weight=1)
        title_label = ttk.Label(frame, text=upper_text(title), style="CardTitle.TLabel")
        title_label.grid(row=0, column=0, sticky="w")
        value = ttk.Label(frame, text="--", style="MainCardValue.TLabel" if main else "CardValue.TLabel")
        value.grid(row=1, column=0, sticky="w", pady=(8, 2))
        hint = ttk.Label(frame, text="", style="CardHint.TLabel")
        hint.grid(row=2, column=0, sticky="w")
        self.cards[key] = (title_label, value, hint)

    def _add_text_panel(self, parent, title: str, key: str, row: int, column: int, columnspan: int):
        frame = ttk.Frame(parent, style="Card.TFrame", padding=16)
        frame.grid(row=row, column=column, columnspan=columnspan, sticky="ew", pady=(12, 0))
        frame.columnconfigure(0, weight=1)
        ttk.Label(frame, text=upper_text(title), style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        text = tk.Text(frame, height=5, wrap="word", bg=theme("card_bg"), fg=theme("body_fg"), relief="flat", font=("Segoe UI", 9))
        text.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        text.configure(state="disabled")
        self.text_panels[key] = text

    def refresh(self):
        now = time.monotonic()
        if not self.wmi_in_flight and (self.full_reading is None or now - self.last_wmi_time >= WMI_POLL_MS / 1000):
            self.wmi_in_flight = True
            threading.Thread(target=self._read_worker, daemon=True).start()
        reading = self._merged_reading()
        self.history.append(reading)
        self.history = self.history[-180:]
        self.render_reading(reading)
        self.after(POLL_MS, self.refresh)

    def _merged_reading(self) -> BatteryReading:
        base = self.full_reading
        reading = replace(base) if base else BatteryReading(timestamp=datetime.now())
        reading.timestamp = datetime.now()
        reading.is_fast = True
        online, charging, percent = get_fast_status()
        if online is not None:
            if base is None or base.online != online:
                # AC durumu degisti, eski oranlar gecersiz
                reading.discharging = not online
                reading.charge_rate_mw = None
                reading.discharge_rate_mw = None
            reading.online = online
        if charging is not None:
            reading.charging = charging
        if percent is not None:
            reading.percent = percent
        return reading

    def _read_worker(self):
        reading = get_battery_reading()
        try:
            self.after(0, self._on_full_reading, reading)
        except (tk.TclError, RuntimeError):
            pass

    def _on_full_reading(self, reading: BatteryReading):
        self.wmi_in_flight = False
        self.last_wmi_time = time.monotonic()
        if reading.error is None:
            self.full_reading = reading
            self._append_capacity_point(reading)
        self.history.append(reading)
        self.history = self.history[-180:]
        self.render_reading(reading, log=True)

    def render_reading(self, reading: BatteryReading, log: bool = False):
        shown_power, is_estimated = display_power(reading, self.history)
        shown_current = display_current(shown_power, reading)
        own_power = estimated_power_from_capacity(self.history)
        self.maybe_start_internet_lookup(reading)
        if log and reading.error is None:
            append_log(reading, shown_power, is_estimated, shown_current)
            self.log_rows += 1
            if shown_power is not None:
                self.power_points.append((reading.timestamp, shown_power))
                cutoff = reading.timestamp - timedelta(days=7)
                if self.power_points and self.power_points[0][0] < cutoff:
                    self.power_points = [point for point in self.power_points if point[0] >= cutoff]
            self.update_trend()

        if reading.error:
            self.status_var.set(reading.error)
            self.set_status_style("Bad.TLabel")
        else:
            if reading.charging:
                self.status_var.set(T("status_charging"))
                self.set_status_style("Good.TLabel")
            elif reading.online:
                self.status_var.set(T("status_plugged"))
                self.set_status_style("Good.TLabel")
            elif reading.discharging:
                self.status_var.set(T("status_battery"))
                self.set_status_style("Warn.TLabel")
            else:
                self.status_var.set(T("status_reading"))
                self.set_status_style("Body.TLabel")

        self.detail_var.set(T("last_update") + datetime.now().strftime(": %H:%M:%S"))
        self.set_card("power", fmt_number(shown_power, "W", 2), rate_hint(reading, shown_power, is_estimated))
        self.set_card("voltage", fmt_number(reading.voltage_v, "V", 2), T("hint_voltage"))
        self.set_card("current", fmt_number(shown_current, "A", 2), T("hint_current"))
        self.set_card("percent", percent_label(reading), reading.battery_name or T("battery_fallback"))
        self.set_card("capacity", fmt_number(reading.remaining_mwh / 1000 if reading.remaining_mwh else None, "Wh", 2), capacity_hint(reading))
        self.set_card("health", health_label(reading), health_hint(reading))
        if reading.discharging and not (reading.charging or reading.online):
            self.set_card("eta", eta_to_empty(reading, shown_power), T("hint_eta_empty"), title=T("card_eta_empty"))
        else:
            self.set_card("eta", eta_to_full(reading, shown_power), T("hint_eta_full"), title=T("card_eta_full"))
        if reading.cycle_count is not None:
            self.set_card("cycles", str(reading.cycle_count), T("hint_cycles"))
        else:
            self.set_card("cycles", T("unsupported"), T("hint_cycles_missing"))
        self.set_card("state", state_display(reading), reading.status_text or "")
        self.set_card("source", source_label(reading, is_estimated), source_hint(reading, is_estimated))
        self.set_card("log", f"{self.log_rows} {T('rows')}", str(LOG_FILE.name))
        self.set_card("report", report_label(reading), report_hint(reading))
        self.set_card("windows_power", fmt_number(reading.power_w, "W", 2), windows_power_hint(reading))
        self.set_card("own_power", fmt_number(own_power, "W", 2), T("hint_own"))
        self.set_card("internet", internet_label(self.internet_result), internet_hint(self.internet_result))
        self.set_card("model", model_label(reading), model_hint(reading))
        self.set_card("usb_devices", str(reading.usb_device_count) if reading.usb_device_count is not None else T("src_none"), T("hint_usb"))
        self.set_card("usb_hubs", str(reading.usb_hub_count) if reading.usb_hub_count is not None else T("src_none"), T("hint_hub"))
        self.set_card("usb_controllers", str(reading.usb_controller_count) if reading.usb_controller_count is not None else T("src_none"), T("hint_controller"))
        self.set_card("port_power", T("no_support"), T("hint_port_watt"))
        self.set_text_panel("usb_list", usb_list_text(reading))
        self.update_tray(reading, shown_power)
        self.draw_chart()

    def update_tray(self, reading: BatteryReading, power_w: float | None):
        if not self.tray.active or reading.error:
            return
        parts = []
        percent = reading.percent
        if percent is not None:
            parts.append(f"%{percent}")
        if power_w is not None:
            parts.append(f"{power_w:+.1f} W")
        parts.append(state_display(reading))
        self.tray.set_tooltip(T("app_title") + "  " + " | ".join(parts))

        if percent is None:
            return
        plugged = bool(reading.charging or reading.online)
        icon_key = (percent, plugged)
        if icon_key != self._tray_icon_key:
            self._tray_icon_key = icon_key
            self.tray.set_percent_icon(percent, plugged)

        notify_ok = self.settings["notifications_enabled"]
        limit = self.settings["charge_limit_percent"]
        limit_on = self.settings["charge_limit_enabled"] and limit < 100

        if limit_on and plugged and percent >= limit:
            now_mono = time.monotonic()
            if notify_ok and now_mono - self._last_limit_notify >= 300:
                self._last_limit_notify = now_mono
                self.tray.notify(T("notify_limit_title"), T("notify_limit_msg").format(percent=percent, limit=limit))
        elif not plugged:
            self._last_limit_notify = 0.0

        if percent >= 100 and plugged and not limit_on:
            if notify_ok and not self.notified_full:
                self.notified_full = True
                self.tray.notify(T("notify_full_title"), T("notify_full_msg"))
        elif percent < 95:
            self.notified_full = False
        if reading.discharging and percent <= 20:
            if notify_ok and not self.notified_low:
                self.notified_low = True
                self.tray.notify(T("notify_low_title"), T("notify_low_msg").format(percent=percent))
        elif percent >= 30 or plugged:
            self.notified_low = False

    def _capacity_history_worker(self):
        power, capacity, stats = load_csv_history()
        try:
            self.after(0, self._set_csv_history, power, capacity, stats)
        except (tk.TclError, RuntimeError):
            pass

    def _set_csv_history(self, power: list[tuple[datetime, float]], capacity: list[tuple[datetime, float]], stats: dict):
        merged = {stamp: value for stamp, value in power}
        for stamp, value in self.power_points:
            merged[stamp] = value
        self.power_points = sorted(merged.items())
        self.capacity_history = capacity
        self.daily_stats = stats
        self.update_trend()
        self.update_stats()
        self.after(300000, lambda: threading.Thread(target=self._capacity_history_worker, daemon=True).start())

    def update_stats(self):
        stats = self.daily_stats
        today = datetime.now().date()
        entry = stats.get(today)
        if entry:
            self.set_card("stat_consumed", f"{entry['consumed_wh']:.1f} Wh", T("stat_today_hint"))
            self.set_card("stat_charged", f"{entry['charged_wh']:.1f} Wh", T("stat_today_hint"))
            battery_time = format_duration(entry["battery_s"] / 3600) if entry["battery_s"] >= 60 else f"0 {T('min')}"
            self.set_card("stat_battery_time", battery_time, T("stat_today_hint"))
            self.set_card("stat_peak", fmt_number(entry["peak_w"] or None, "W", 1), T("stat_today_hint"))
        else:
            for key in ("stat_consumed", "stat_charged", "stat_battery_time", "stat_peak"):
                self.set_card(key, "--", T("stat_none"))
        lines = []
        for day in sorted(stats.keys(), reverse=True)[:7]:
            data = stats[day]
            battery_time = format_duration(data["battery_s"] / 3600) if data["battery_s"] >= 60 else f"0 {T('min')}"
            lines.append(
                f"{day:%d.%m}   -{data['consumed_wh']:.1f} Wh {T('stat_consumption')}   "
                f"+{data['charged_wh']:.1f} Wh {T('stat_charge_word')}   "
                f"{battery_time} {T('stat_battery_word')}   "
                f"{T('stat_peak_word')} {data['peak_w']:.1f} W"
            )
        self.set_text_panel("stats_list", "\n".join(lines) if lines else T("stat_none"))

    def _append_capacity_point(self, reading: BatteryReading):
        if not reading.full_charged_capacity_mwh:
            return
        capacity = reading.full_charged_capacity_mwh / 1000
        if self.capacity_history and self.capacity_history[-1][0].date() == reading.timestamp.date():
            self.capacity_history[-1] = (reading.timestamp, capacity)
        else:
            self.capacity_history.append((reading.timestamp, capacity))

    def update_trend(self):
        points = self.capacity_history
        baseline_mwh = health_baseline_mwh(self.full_reading) if self.full_reading else None
        baseline_wh = baseline_mwh / 1000 if baseline_mwh else None
        current_wh = points[-1][1] if points else None
        first_wh = baseline_wh or (points[0][1] if points else None)
        self.set_card("trend_first", fmt_number(first_wh, "Wh", 1), T("trend_ref_cap") if baseline_wh else T("trend_first_rec"))
        self.set_card("trend_now", fmt_number(current_wh, "Wh", 1), T("trend_now_hint"))
        if first_wh and current_wh:
            wear = max((1 - current_wh / first_wh) * 100, 0)
            self.set_card("trend_wear", f"%{wear:.0f}", T("trend_wear_hint"))
        else:
            self.set_card("trend_wear", T("trend_waiting"), T("trend_collecting"))
        span = f"{points[0][0]:%d.%m.%Y} - {points[-1][0]:%d.%m.%Y}" if points else ""
        self.set_card("trend_data", f"{len(points)} {T('days')}" if points else T("report_none"), span or T("trend_scanning"))
        self.draw_trend()

    def draw_trend(self):
        canvas = self.trend_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 100)
        margin = 20
        bottom = height - margin
        canvas.create_line(margin, bottom, width - margin, bottom, fill=theme("axis"))
        points = self.capacity_history
        baseline_mwh = health_baseline_mwh(self.full_reading) if self.full_reading else None
        baseline_wh = baseline_mwh / 1000 if baseline_mwh else None
        if not points:
            canvas.create_text(
                width / 2,
                height / 2,
                text=T("trend_empty"),
                fill=theme("card_hint"),
                font=("Segoe UI", 9),
            )
            return
        values = [value for _, value in points]
        top_v = max(values + ([baseline_wh] if baseline_wh else [])) * 1.02
        low_v = min(values) * 0.98
        if top_v - low_v < 1:
            top_v += 1
            low_v -= 1
        usable_w = width - margin * 2
        usable_h = height - margin * 2

        def y_at(value: float) -> float:
            return margin + usable_h - (value - low_v) / (top_v - low_v) * usable_h

        if baseline_wh:
            base_y = y_at(baseline_wh)
            canvas.create_line(margin, base_y, width - margin, base_y, fill=theme("gridline"), dash=(4, 3))
            canvas.create_text(
                width - margin - 4, base_y + 9, text=f"{T('ref_label')} {baseline_wh:.1f} Wh",
                anchor="e", fill=theme("chart_label"), font=("Segoe UI", 8),
            )
        if len(points) == 1:
            x = margin + usable_w / 2
            y = y_at(values[0])
            canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=theme("chart_pos"), outline="")
            canvas.create_text(x, y - 14, text=f"{values[0]:.1f} Wh", fill=theme("card_value"), font=("Segoe UI", 9))
        else:
            coords = []
            for idx, (_, value) in enumerate(points):
                coords.extend([margin + usable_w * idx / (len(points) - 1), y_at(value)])
            canvas.create_line(*coords, fill=theme("chart_pos"), width=3, smooth=True)
        canvas.create_text(margin, bottom + 2, text=f"{points[0][0]:%d.%m}", anchor="nw", fill=theme("chart_label"), font=("Segoe UI", 8))
        canvas.create_text(width - margin, bottom + 2, text=f"{points[-1][0]:%d.%m}", anchor="ne", fill=theme("chart_label"), font=("Segoe UI", 8))

    def _on_language_change(self, _event=None):
        selected = self.language_var.get()
        lang = next((code for code, name in LANGUAGE_NAMES.items() if name == selected), None)
        if lang is None or lang == _language:
            return
        set_language(lang)
        config = load_config()
        config["language"] = lang
        save_config(config)
        self.rebuild_ui()

    def rebuild_ui(self):
        self.cards = {}
        self.text_panels = {}
        for child in self.winfo_children():
            child.destroy()
        self.title(T("app_title"))
        self._build_style()
        self._build_ui()
        if self.history:
            self.render_reading(self.history[-1])
        self.update_trend()
        self.update_stats()

    def show_window(self):
        self.deiconify()
        self.lift()
        self.focus_force()

    def hide_to_tray(self):
        self.withdraw()
        if not self.tray_hint_shown:
            self.tray_hint_shown = True
            self.tray.notify(T("app_title"), T("tray_hidden_msg"))

    def quit_app(self):
        self.tray.destroy()
        self.destroy()

    def set_status_style(self, style_name: str):
        self.status_label.configure(style=style_name)

    def set_card(self, key: str, value: str, hint: str, title: str | None = None):
        title_label, value_label, hint_label = self.cards[key]
        if title is not None:
            title_label.configure(text=upper_text(title))
        value_label.configure(text=value)
        hint_label.configure(text=hint)

    def set_text_panel(self, key: str, value: str):
        text = self.text_panels[key]
        text.configure(state="normal")
        text.delete("1.0", "end")
        text.insert("1.0", value)
        text.configure(state="disabled")

    def maybe_start_internet_lookup(self, reading: BatteryReading):
        if self.internet_lookup_started or reading.error:
            return
        self.internet_lookup_started = True
        self.internet_result = {"status": "searching", "capacity_wh": None, "query": model_query_text(reading)}
        thread = threading.Thread(
            target=self._internet_worker,
            args=(reading.manufacturer, reading.model, reading.sku),
            daemon=True,
        )
        thread.start()

    def _internet_worker(self, manufacturer: str | None, model: str | None, sku: str | None):
        result = lookup_internet_battery_spec(manufacturer, model, sku)
        self.after(0, self._set_internet_result, result)

    def _set_internet_result(self, result: dict[str, str | float | None]):
        self.internet_result = result
        self.set_card("internet", internet_label(result), internet_hint(result))

    def draw_chart(self):
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 400)
        height = max(self.canvas.winfo_height(), 120)
        margin = 22
        bottom = height - margin
        self.canvas.create_rectangle(0, 0, width, height, fill=theme("card_bg"), outline="")
        self.canvas.create_line(margin, bottom, width - margin, bottom, fill=theme("axis"))
        self.canvas.create_line(margin, margin, margin, bottom, fill=theme("axis"))

        hours = self.chart_range_hours.get()
        window_end = datetime.now()
        window_start = window_end - timedelta(hours=hours)
        raw = [point for point in self.power_points if point[0] >= window_start]
        points = downsample_points(raw, CHART_POINTS)
        self._chart_hits = []
        if len(points) < 2:
            self.canvas.create_text(
                width / 2,
                height / 2,
                text=T("chart_empty"),
                fill=theme("card_hint"),
                font=("Segoe UI", 10),
            )
            return

        values = [value for _, value in points]
        min_v = min(min(values), 0.0)
        max_v = max(max(values), 0.0)
        if max_v - min_v < 0.5:
            min_v -= 1
            max_v += 1
        usable_w = width - margin * 2
        usable_h = height - margin * 2
        span_seconds = (window_end - window_start).total_seconds()

        def x_at(stamp: datetime) -> float:
            return margin + usable_w * (stamp - window_start).total_seconds() / span_seconds

        def y_at(value: float) -> float:
            return margin + usable_h - (value - min_v) / (max_v - min_v) * usable_h

        zero_y = y_at(0)
        self.canvas.create_line(margin, zero_y, width - margin, zero_y, fill=theme("gridline"), dash=(4, 3))
        self.canvas.create_text(width - margin - 4, zero_y - 9, text="0 W", anchor="e", fill=theme("chart_label"), font=("Segoe UI", 8))

        gap_limit = max(span_seconds / CHART_POINTS * 3, 120)
        previous = points[0]
        for current in points[1:]:
            if (current[0] - previous[0]).total_seconds() <= gap_limit:
                average = (previous[1] + current[1]) / 2
                color = theme("chart_pos") if average >= 0 else theme("chart_neg")
                self.canvas.create_line(
                    x_at(previous[0]), y_at(previous[1]), x_at(current[0]), y_at(current[1]),
                    fill=color, width=3,
                )
            previous = current

        self._chart_hits = [(x_at(stamp), y_at(value), stamp, value) for stamp, value in points]

        time_format = "%H:%M" if hours <= 24 and points[0][0].date() == points[-1][0].date() else "%d.%m %H:%M"
        self.canvas.create_text(margin + 4, margin, text=f"{max_v:.1f} W", anchor="nw", fill=theme("card_hint"), font=("Segoe UI", 9))
        self.canvas.create_text(margin + 4, bottom - 18, text=f"{min_v:.1f} W", anchor="nw", fill=theme("card_hint"), font=("Segoe UI", 9))
        self.canvas.create_text(margin, bottom + 4, text=window_start.strftime(time_format), anchor="nw", fill=theme("chart_label"), font=("Segoe UI", 8))
        self.canvas.create_text(width - margin, bottom + 4, text=window_end.strftime(time_format), anchor="ne", fill=theme("chart_label"), font=("Segoe UI", 8))

    def _on_chart_hover(self, event):
        self.canvas.delete("hover")
        if not self._chart_hits:
            return
        x, y, stamp, value = min(self._chart_hits, key=lambda hit: abs(hit[0] - event.x))
        if abs(x - event.x) > 40:
            return
        width = max(self.canvas.winfo_width(), 400)
        height = max(self.canvas.winfo_height(), 120)
        margin = 22
        self.canvas.create_line(x, margin, x, height - margin, fill=theme("gridline"), dash=(2, 2), tags="hover")
        self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=theme("card_value"), outline=theme("card_bg"), tags="hover")
        stamp_format = "%H:%M" if self.chart_range_hours.get() <= 24 else "%d.%m %H:%M"
        label = f"{stamp.strftime(stamp_format)}   {value:.1f} W"
        anchor = "w" if event.x < width / 2 else "e"
        text_x = x + 10 if anchor == "w" else x - 10
        text_y = min(max(y - 16, margin + 10), height - margin - 10)
        text_id = self.canvas.create_text(
            text_x, text_y, text=label, anchor=anchor,
            fill=theme("card_value"), font=("Segoe UI", 9, "bold"), tags="hover",
        )
        box = self.canvas.bbox(text_id)
        rect_id = self.canvas.create_rectangle(
            box[0] - 5, box[1] - 3, box[2] + 5, box[3] + 3,
            fill=theme("card_bg"), outline=theme("axis"), tags="hover",
        )
        self.canvas.tag_raise(text_id, rect_id)


def rate_hint(reading: BatteryReading, shown_power: float | None, is_estimated: bool) -> str:
    if is_estimated:
        return T("rate_estimated")
    if shown_power == 0 and reading.online and battery_is_full(reading):
        return T("rate_full")
    if shown_power is None and reading.power_w == 0 and (reading.charging or reading.online):
        return T("rate_zero")
    if shown_power is None:
        return T("rate_none")
    if shown_power >= 0:
        return T("rate_in")
    return T("rate_out")


def percent_label(reading: BatteryReading) -> str:
    if reading.percent is not None:
        return f"%{reading.percent}"
    calculated = capacity_percent(reading)
    if calculated is not None:
        return f"%{calculated:.0f}"
    return T("unsupported")


def source_label(reading: BatteryReading, is_estimated: bool) -> str:
    if reading.error:
        return T("src_none")
    if is_estimated:
        return T("src_estimate")
    if reading.power_w not in (None, 0):
        return T("src_driver")
    if reading.power_w == 0:
        return "WMI 0 W"
    return "WMI"


def source_hint(reading: BatteryReading, is_estimated: bool) -> str:
    if is_estimated:
        return T("srch_capacity")
    if reading.power_w == 0:
        return T("srch_hidden")
    return T("srch_wmi")


def windows_power_hint(reading: BatteryReading) -> str:
    if reading.power_w is None:
        return T("winp_none")
    if reading.power_w == 0 and (reading.charging or reading.online):
        return T("winp_zero")
    return "WMI ChargeRate/DischargeRate"


def internet_status_text(result: dict[str, str | float | None]) -> str:
    status = str(result.get("status") or "waiting")
    key = f"net_{status}"
    return T(key) if key in TEXTS else status


def internet_label(result: dict[str, str | float | None]) -> str:
    value = result.get("capacity_wh")
    if isinstance(value, (int, float)):
        return f"{value:.1f} Wh"
    return internet_status_text(result)


def internet_hint(result: dict[str, str | float | None]) -> str:
    query = str(result.get("query") or "")
    if query:
        return f"{internet_status_text(result)}: {query[:42]}"
    return T("net_hint")


def model_query_text(reading: BatteryReading) -> str:
    return " ".join(part for part in (reading.manufacturer, reading.model, reading.sku) if part)


def model_label(reading: BatteryReading) -> str:
    if reading.model:
        return shorten(reading.model, 18)
    return T("model_unknown")


def model_hint(reading: BatteryReading) -> str:
    text = model_query_text(reading)
    return shorten(text, 48) if text else T("model_none")


def shorten(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[: max(limit - 1, 1)] + "..."


def usb_list_text(reading: BatteryReading) -> str:
    names = reading.usb_device_names or []
    if not names:
        return T("usb_none")
    lines = [f"- {shorten(name, 96)}" for name in names[:12]]
    if len(names) > 12:
        lines.append(f"... {len(names) - 12} {T('usb_more')}")
    lines.append("")
    lines.append(T("usb_note"))
    return "\n".join(lines)


def report_label(reading: BatteryReading) -> str:
    if reading.report_sample_count is None:
        return T("report_none")
    return f"{reading.report_sample_count} {T('report_measurements')}"


def baseline_source_text(source: str | None) -> str:
    mapping = {"Windows ilk referans": T("src_windows_initial"), "Kendi maksimum": T("src_own_max")}
    return mapping.get(source or "", source or T("ref_label"))


def report_hint(reading: BatteryReading) -> str:
    if reading.report_baseline_mwh:
        return f"{baseline_source_text(reading.report_baseline_source)}: {reading.report_baseline_mwh / 1000:.2f} Wh"
    return str(REPORT_FILE.name)


def state_label(reading: BatteryReading) -> str:
    """CSV icin dil-bagimsiz durum etiketi."""
    if reading.error:
        return "Hata"
    if reading.charging:
        return "Sarj"
    if reading.online:
        return "AC"
    if reading.discharging:
        return "Pil"
    return "Bilinmiyor"


def state_display(reading: BatteryReading) -> str:
    if reading.error:
        return T("state_error")
    if reading.charging:
        return T("state_charge")
    if reading.online:
        return T("state_ac")
    if reading.discharging:
        return T("state_battery")
    return T("state_unknown")


if __name__ == "__main__":
    set_language(detect_language())
    set_theme(detect_theme())
    app = BatteryApp(enable_dpi_awareness())
    app.mainloop()
