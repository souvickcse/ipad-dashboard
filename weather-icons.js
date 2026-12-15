/* Weather icons as inline SVG: same look on every device (emoji differ, and
   iOS 12 has no fog emoji). ES5 only, for Safari 12.
   weatherIcon(code, isDay, sizePx) -> SVG markup; weatherLabel(code) -> text. */
(function () {
  var SUN = "#FDB833", MOON = "#E9E4C8", CLOUD = "#D5DDE8", CLOUD_DARK = "#8D9AAE",
      RAIN = "#5AA9FF", SNOW = "#FFFFFF", BOLT = "#FFD23F", FOG = "#9AA6B8";

  // Cloud outline in a 64x64 box (flat bottom, three puffs).
  var CLOUD_PATH = "M17 46 H47 A9.5 9.5 0 0 0 47.5 27 A14 14 0 0 0 20.5 25.5 A10.3 10.3 0 0 0 17 46 Z";

  function cloud(color, dx, dy, scale) {
    return '<path d="' + CLOUD_PATH + '" fill="' + color + '" transform="translate(' + (dx || 0) + ' ' + (dy || 0) +
      ') scale(' + (scale || 1) + ')"/>';
  }
  function sun(cx, cy, r) {
    var s = '<circle cx="' + cx + '" cy="' + cy + '" r="' + r + '" fill="' + SUN + '"/>';
    for (var i = 0; i < 8; i++) {
      var a = i * Math.PI / 4, r1 = r * 1.45, r2 = r * 1.95;
      s += '<line x1="' + (cx + Math.cos(a) * r1).toFixed(1) + '" y1="' + (cy + Math.sin(a) * r1).toFixed(1) +
        '" x2="' + (cx + Math.cos(a) * r2).toFixed(1) + '" y2="' + (cy + Math.sin(a) * r2).toFixed(1) +
        '" stroke="' + SUN + '" stroke-width="' + (r * 0.36).toFixed(1) + '" stroke-linecap="round"/>';
    }
    return s;
  }
  function moon(cx, cy, r) {
    // crescent: big disc minus a disc offset up-right
    var k = r * 0.78;
    return '<path d="M' + (cx + r * 0.25) + ' ' + (cy - r) +
      ' A' + r + ' ' + r + ' 0 1 0 ' + (cx + r) + ' ' + (cy + r * 0.3) +
      ' A' + k + ' ' + k + ' 0 1 1 ' + (cx + r * 0.25) + ' ' + (cy - r) + ' Z" fill="' + MOON + '"/>';
  }
  function drops(n, len, color, width) {
    var s = "", xs = n === 2 ? [27, 39] : n === 3 ? [22, 32, 42] : [19, 27, 35, 43];
    for (var i = 0; i < xs.length; i++) {
      s += '<line x1="' + xs[i] + '" y1="47" x2="' + (xs[i] - len * 0.35).toFixed(1) + '" y2="' + (47 + len) +
        '" stroke="' + color + '" stroke-width="' + width + '" stroke-linecap="round"/>';
    }
    return s;
  }
  function flakes() {
    var s = "", pts = [[22, 52], [32, 57], [42, 52]];
    for (var i = 0; i < pts.length; i++) {
      var x = pts[i][0], y = pts[i][1];
      s += '<g stroke="' + SNOW + '" stroke-width="2.4" stroke-linecap="round">' +
        '<line x1="' + (x - 4) + '" y1="' + y + '" x2="' + (x + 4) + '" y2="' + y + '"/>' +
        '<line x1="' + (x - 2) + '" y1="' + (y - 3.5) + '" x2="' + (x + 2) + '" y2="' + (y + 3.5) + '"/>' +
        '<line x1="' + (x - 2) + '" y1="' + (y + 3.5) + '" x2="' + (x + 2) + '" y2="' + (y - 3.5) + '"/></g>';
    }
    return s;
  }

  function kind(code) {
    if (code <= 1) return "clear";
    if (code === 2) return "partly";
    if (code === 3) return "cloudy";
    if (code === 45 || code === 48) return "fog";
    if (code >= 51 && code <= 57) return "drizzle";
    if (code === 65 || code === 67 || code === 82) return "heavy";
    if ((code >= 61 && code <= 67) || code === 80 || code === 81) return "rain";
    if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "snow";
    if (code >= 95) return "storm";
    return "cloudy";
  }

  function body(k, day) {
    switch (k) {
      case "clear": return day ? sun(32, 32, 11) : moon(32, 32, 17);
      case "partly": return (day ? sun(23, 23, 8) : moon(24, 22, 11)) + cloud(CLOUD, 4, 6, 0.95);
      case "cloudy": return cloud(CLOUD_DARK, 8, -4, 0.8) + cloud(CLOUD, -2, 4);
      case "fog": return cloud(CLOUD, 0, -6) +
        '<g stroke="' + FOG + '" stroke-width="3.6" stroke-linecap="round">' +
        '<line x1="14" y1="49" x2="44" y2="49"/><line x1="22" y1="56" x2="52" y2="56"/></g>';
      case "drizzle": return cloud(CLOUD, 0, -6) + drops(2, 6, RAIN, 3.2);
      case "rain": return cloud(CLOUD, 0, -6) + drops(3, 10, RAIN, 3.4);
      case "heavy": return cloud(CLOUD_DARK, 0, -6) + drops(4, 13, RAIN, 3.4);
      case "snow": return cloud(CLOUD, 0, -6) + flakes();
      case "storm": return cloud(CLOUD_DARK, 0, -6) +
        '<path d="M34 41 L25 54 H32 L28 63 L41 48 H34 L38 41 Z" fill="' + BOLT + '"/>';
    }
    return cloud(CLOUD);
  }

  var LABELS = { 0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Cloudy", 45: "Fog", 48: "Fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Drizzle", 56: "Freezing drizzle", 57: "Freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain", 67: "Freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains", 80: "Showers", 81: "Showers",
    82: "Heavy showers", 85: "Snow showers", 86: "Snow showers", 95: "Thunderstorm", 96: "Thunderstorm",
    99: "Thunderstorm" };

  window.weatherIcon = function (code, isDay, size) {
    return '<svg viewBox="0 0 64 64" width="' + size + '" height="' + size + '" aria-hidden="true">' +
      body(kind(code), isDay) + '</svg>';
  };
  window.weatherLabel = function (code) { return LABELS[code] || ""; };
})();
