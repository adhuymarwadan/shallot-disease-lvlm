import 'dart:convert';

/// Hasil mentah dari POST /predict.
class PredictResult {
  final String label;
  final String? confidence;
  final Map<String, dynamic> info;
  final String raw;

  PredictResult({
    required this.label,
    required this.confidence,
    required this.info,
    required this.raw,
  });

  factory PredictResult.fromJson(Map<String, dynamic> json) {
    return PredictResult(
      label: json['label'] as String,
      confidence: json['confidence'] as String?,
      info: Map<String, dynamic>.from(json['info'] as Map? ?? {}),
      raw: json['raw'] as String,
    );
  }
}

/// Satu baris riwayat scan, tersimpan di SQLite lokal.
/// `info` disimpan apa adanya dari respons API (bukan disalin ulang ke Dart)
/// supaya tidak ada dua sumber kebenaran untuk data penyakit.
class ScanRecord {
  final int? id;
  final String imagePath;
  final String label;
  final String? confidence;
  final Map<String, dynamic> info;
  final String raw;
  final String createdAt;

  ScanRecord({
    this.id,
    required this.imagePath,
    required this.label,
    required this.confidence,
    required this.info,
    required this.raw,
    required this.createdAt,
  });

  factory ScanRecord.fromPredict(PredictResult result, String imagePath) {
    return ScanRecord(
      imagePath: imagePath,
      label: result.label,
      confidence: result.confidence,
      info: result.info,
      raw: result.raw,
      createdAt: DateTime.now().toIso8601String(),
    );
  }

  Map<String, dynamic> toMap() {
    return {
      if (id != null) 'id': id,
      'image_path': imagePath,
      'label': label,
      'confidence': confidence,
      'info_json': jsonEncode(info),
      'raw': raw,
      'created_at': createdAt,
    };
  }

  factory ScanRecord.fromMap(Map<String, dynamic> map) {
    return ScanRecord(
      id: map['id'] as int?,
      imagePath: map['image_path'] as String,
      label: map['label'] as String,
      confidence: map['confidence'] as String?,
      info: Map<String, dynamic>.from(
          jsonDecode(map['info_json'] as String) as Map),
      raw: map['raw'] as String,
      createdAt: map['created_at'] as String,
    );
  }
}
