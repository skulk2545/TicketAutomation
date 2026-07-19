class TicketModel {
  final int id;
  final String title;
  final String description;
  final String status;
  final String priority;
  final String? category;
  final double aiConfidence;
  final String? sentiment;
  final String? rootCause;
  final String? suggestedResolution;
  final DateTime? slaDeadline;
  final bool escalated;
  final int versionId;
  final DateTime createdAt;

  TicketModel({
    required this.id,
    required this.title,
    required this.description,
    required this.status,
    required this.priority,
    this.category,
    required this.aiConfidence,
    this.sentiment,
    this.rootCause,
    this.suggestedResolution,
    this.slaDeadline,
    required this.escalated,
    required this.versionId,
    required this.createdAt,
  });

  factory TicketModel.fromJson(Map<String, dynamic> json) {
    return TicketModel(
      id: json['id'],
      title: json['title'],
      description: json['description'],
      status: json['status'],
      priority: json['priority'],
      category: json['category'],
      aiConfidence: (json['ai_confidence'] as num).toDouble(),
      sentiment: json['sentiment'],
      rootCause: json['root_cause'],
      suggestedResolution: json['suggested_resolution'],
      slaDeadline: json['sla_deadline'] != null ? DateTime.parse(json['sla_deadline']) : null,
      escalated: json['escalated'] ?? false,
      versionId: json['version_id'] ?? 1,
      createdAt: DateTime.parse(json['created_at']),
    );
  }
}
