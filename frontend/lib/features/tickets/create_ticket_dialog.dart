import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:frontend/features/tickets/tickets_provider.dart';

class CreateTicketDialog extends ConsumerStatefulWidget {
  const CreateTicketDialog({super.key});

  @override
  ConsumerState<CreateTicketDialog> createState() => _CreateTicketDialogState();
}

class _CreateTicketDialogState extends ConsumerState<CreateTicketDialog> {
  final _titleController = TextEditingController();
  final _descController = TextEditingController();
  final _formKey = GlobalKey<FormState>();
  bool _submitting = false;

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: const Text('Create New Support Ticket'),
      content: Form(
        key: _formKey,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextFormField(
              controller: _titleController,
              decoration: const InputDecoration(
                labelText: 'Brief Title',
                border: OutlineInputBorder(),
              ),
              validator: (val) => val == null || val.isEmpty ? 'Title required' : null,
            ),
            const SizedBox(height: 16),
            TextFormField(
              controller: _descController,
              maxLines: 4,
              decoration: const InputDecoration(
                labelText: 'Detailed Description',
                alignLabelWithHint: true,
                border: OutlineInputBorder(),
              ),
              validator: (val) => val == null || val.isEmpty ? 'Description required' : null,
            ),
          ],
        ),
      ),
      actions: [
        TextButton(
          onPressed: _submitting ? null : () => Navigator.pop(context),
          child: const Text('Cancel'),
        ),
        ElevatedButton(
          onPressed: _submitting
              ? null
              : () async {
                  if (_formKey.currentState!.validate()) {
                    setState(() => _submitting = true);
                    final success = await ref.read(ticketsProvider.notifier).createTicket(
                          _titleController.text,
                          _descController.text,
                        );
                    if (success) {
                      Navigator.pop(context);
                    } else {
                      setState(() => _submitting = false);
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('Failed to submit ticket')),
                      );
                    }
                  }
                },
          child: _submitting ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator()) : const Text('Submit'),
        ),
      ],
    );
  }
}
