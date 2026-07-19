import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:frontend/features/tickets/ticket_model.dart';
import 'package:frontend/features/tickets/tickets_provider.dart';

class TicketDetailScreen extends ConsumerStatefulWidget {
  final TicketModel ticket;
  const TicketDetailScreen({super.key, required this.ticket});

  @override
  ConsumerState<TicketDetailScreen> createState() => _TicketDetailScreenState();
}

class _TicketDetailScreenState extends ConsumerState<TicketDetailScreen> {
  @override
  Widget build(BuildContext context) {
    final t = widget.ticket;
    final isSlaBreached = t.slaDeadline != null && t.slaDeadline!.isBefore(DateTime.now());

    return Scaffold(
      appBar: AppBar(
        title: Text('Ticket Details: #${t.id}'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Status and Priority Badges
            Row(
              children: [
                Chip(
                  label: Text(t.status),
                  backgroundColor: t.status == 'Resolved' ? Colors.green.shade100 : Colors.blue.shade100,
                ),
                const SizedBox(width: 8),
                Chip(
                  label: Text('Priority: ${t.priority}'),
                  backgroundColor: t.priority == 'Critical' ? Colors.red.shade100 : Colors.amber.shade100,
                ),
                const Spacer(),
                if (t.slaDeadline != null)
                  Text(
                    isSlaBreached ? 'SLA BREACHED' : 'SLA Target: ${t.slaDeadline.toString()}',
                    style: TextStyle(color: isSlaBreached ? Colors.red : Colors.green, fontWeight: FontWeight.bold),
                  ),
              ],
            ),
            const SizedBox(height: 16),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(t.title, style: Theme.of(context).textTheme.titleMedium),
                    const Divider(height: 32),
                    Text(t.description),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 24),
            // AI Prediction Panel
            Card(
              color: Colors.blue.shade50,
              child: Padding(
                padding: const EdgeInsets.all(24.0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        const Icon(Icons.psychology, color: Colors.blue),
                        const SizedBox(width: 8),
                        Text('AI Operations Assistant', style: Theme.of(context).textTheme.titleMedium),
                      ],
                    ),
                    const Divider(height: 32),
                    Text('Predicted Category: ${t.category ?? 'Processing...'} (Confidence: ${(t.aiConfidence * 100).toStringAsFixed(1)}%)'),
                    const SizedBox(height: 8),
                    Text('Sentiment Analysis: ${t.sentiment ?? 'N/A'}'),
                    const SizedBox(height: 16),
                    Text('Possible Root Cause:', style: TextStyle(fontWeight: FontWeight.bold)),
                    Text(t.rootCause ?? 'Generating suggestions...'),
                    const SizedBox(height: 16),
                    Text('Suggested Resolution Path:', style: TextStyle(fontWeight: FontWeight.bold)),
                    Text(t.suggestedResolution ?? 'Awaiting auto-triage output...'),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
