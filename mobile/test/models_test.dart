// Unit test murni Dart (tanpa device) untuk logika parsing/mapping —
// bagian yang paling gampang salah, jadi yang paling perlu dites.
import 'package:flutter_test/flutter_test.dart';
import 'package:shallot_disease_app/models.dart';

void main() {
  test('PredictResult.fromJson mem-parsing respons /predict', () {
    // Contoh nyata dari respons live app/api.py (diverifikasi sebelumnya).
    final json = {
      'label': 'Rust',
      'confidence': 'High',
      'info': {
        'patogen': 'Puccinia allii (jamur karat)',
        'penyebab': 'Kelembapan tinggi, suhu sedang.',
        'gejala': 'Pustul oranye-kemerahan.',
        'penanganan': 'Buang daun terinfeksi.',
      },
      'raw': 'CLASS: Rust\nCONFIDENCE: High\nKEY FEATURE: pustules',
    };

    final result = PredictResult.fromJson(json);

    expect(result.label, 'Rust');
    expect(result.confidence, 'High');
    expect(result.info['patogen'], 'Puccinia allii (jamur karat)');
    expect(result.raw, contains('CLASS: Rust'));
  });

  test('ScanRecord toMap/fromMap roundtrip tidak kehilangan data', () {
    final result = PredictResult.fromJson({
      'label': 'Healthy Leaf',
      'confidence': null,
      'info': {'patogen': '—'},
      'raw': 'CLASS: Healthy Leaf',
    });
    final original = ScanRecord.fromPredict(result, '/data/img123.jpg');

    final roundTripped = ScanRecord.fromMap(original.toMap());

    expect(roundTripped.imagePath, original.imagePath);
    expect(roundTripped.label, original.label);
    expect(roundTripped.confidence, isNull);
    expect(roundTripped.info['patogen'], '—');
    expect(roundTripped.createdAt, original.createdAt);
  });
}
