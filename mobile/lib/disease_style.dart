import 'package:flutter/material.dart';

/// Ikon + warna per kelas — versi Flutter dari CLASS_STYLE di
/// app/streamlit_app.py, supaya bahasa visual konsisten antar demo web
/// dan app mobile.
class DiseaseStyle {
  final IconData icon;
  final Color color;
  const DiseaseStyle(this.icon, this.color);
}

const Map<String, DiseaseStyle> _diseaseStyles = {
  'Purple Blotch': DiseaseStyle(Icons.blur_circular, Color(0xFF8E24AA)),
  'Botrytis Leaf Blight': DiseaseStyle(Icons.grain, Color(0xFF6D4C41)),
  'Downy Mildew': DiseaseStyle(Icons.cloud, Color(0xFF5E35B1)),
  'Rust': DiseaseStyle(Icons.whatshot, Color(0xFFE64A19)),
  'Healthy Leaf': DiseaseStyle(Icons.eco, Color(0xFF2E7D32)),
};

const DiseaseStyle _unknownStyle = DiseaseStyle(Icons.help_outline, Colors.grey);

DiseaseStyle styleFor(String label) => _diseaseStyles[label] ?? _unknownStyle;
