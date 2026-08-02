import 'dart:io';
import 'package:flutter/material.dart';

import '../disease_style.dart';
import '../models.dart';

class ResultScreen extends StatelessWidget {
  final ScanRecord record;
  const ResultScreen({super.key, required this.record});

  @override
  Widget build(BuildContext context) {
    final info = record.info;
    final style = styleFor(record.label);

    return Scaffold(
      appBar: AppBar(title: const Text('Hasil Deteksi')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(16),
            child: Image.file(
              File(record.imagePath),
              height: 220,
              width: double.infinity,
              fit: BoxFit.cover,
            ),
          ),
          const SizedBox(height: 16),
          _HeaderCard(label: record.label, confidence: record.confidence, style: style),
          if (info.isNotEmpty) ...[
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    _infoRow(context, Icons.coronavirus_outlined, 'Patogen', info['patogen']),
                    _infoRow(context, Icons.cloud_outlined, 'Penyebab', info['penyebab']),
                    _infoRow(context, Icons.visibility_outlined, 'Gejala', info['gejala']),
                    _infoRow(context, Icons.healing_outlined, 'Penanganan', info['penanganan'],
                        isLast: true),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 12),
            Text(
              'Info penyakit bersifat referensi umum — verifikasi dengan '
              'penyuluh/sumber agronomi resmi.',
              style: Theme.of(context)
                  .textTheme
                  .bodySmall
                  ?.copyWith(fontStyle: FontStyle.italic),
            ),
          ],
          const SizedBox(height: 16),
          Card(
            child: ExpansionTile(
              shape: const RoundedRectangleBorder(side: BorderSide.none),
              title: const Text('Output mentah model'),
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                  child: Text(record.raw),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _infoRow(BuildContext context, IconData icon, String label, dynamic value,
      {bool isLast = false}) {
    if (value == null || value == '—') return const SizedBox.shrink();
    return Padding(
      padding: EdgeInsets.only(bottom: isLast ? 0 : 14),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 20, color: Theme.of(context).colorScheme.primary),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(label,
                    style: Theme.of(context)
                        .textTheme
                        .labelMedium
                        ?.copyWith(fontWeight: FontWeight.w600)),
                const SizedBox(height: 2),
                Text(value.toString(), style: Theme.of(context).textTheme.bodyMedium),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _HeaderCard extends StatelessWidget {
  final String label;
  final String? confidence;
  final DiseaseStyle style;
  const _HeaderCard({required this.label, required this.confidence, required this.style});

  @override
  Widget build(BuildContext context) {
    return Card(
      color: style.color.withOpacity(0.1),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            CircleAvatar(
              radius: 26,
              backgroundColor: style.color.withOpacity(0.15),
              child: Icon(style.icon, color: style.color, size: 28),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(label,
                      style: Theme.of(context)
                          .textTheme
                          .titleLarge
                          ?.copyWith(fontWeight: FontWeight.bold, color: style.color)),
                  if (confidence != null) ...[
                    const SizedBox(height: 4),
                    Text('Keyakinan: $confidence',
                        style: Theme.of(context).textTheme.bodyMedium),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
