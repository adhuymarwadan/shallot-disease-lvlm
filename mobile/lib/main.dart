import 'package:flutter/material.dart';

import 'screens/home_screen.dart';
import 'theme.dart';

void main() {
  runApp(const ShallotDiseaseApp());
}

class ShallotDiseaseApp extends StatelessWidget {
  const ShallotDiseaseApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Deteksi Penyakit Bawang Merah',
      theme: buildAppTheme(),
      home: const HomeScreen(),
    );
  }
}
