import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

import 'config.dart';
import 'models.dart';

/// Panggil POST /predict (app/api.py). Pesan error backend (field `detail`
/// dari HTTPException) diteruskan apa adanya, bukan pesan generik.
Future<PredictResult> predictDisease(File image, {String prompt = 'enhanced_v2'}) async {
  final uri = Uri.parse('$backendBaseUrl/predict?prompt=$prompt');
  final request = http.MultipartRequest('POST', uri)
    ..files.add(await http.MultipartFile.fromPath('file', image.path));

  final streamed = await request.send();
  final response = await http.Response.fromStream(streamed);

  if (response.statusCode != 200) {
    throw Exception(_errorDetail(response));
  }
  return PredictResult.fromJson(jsonDecode(response.body) as Map<String, dynamic>);
}

String _errorDetail(http.Response response) {
  try {
    final body = jsonDecode(response.body) as Map<String, dynamic>;
    return body['detail'] as String? ?? 'Gagal memanggil server (${response.statusCode})';
  } catch (_) {
    return 'Gagal memanggil server (${response.statusCode})';
  }
}
