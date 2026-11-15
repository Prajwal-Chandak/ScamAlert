class UserModel {
  final String id;
  final String email;
  final String fullName;
  final String role; // 'user', 'moderator', 'admin'
  final int reputationScore;
  final bool isVerified;
  final bool isActive;
  final String? createdAt;

  UserModel({
    required this.id,
    required this.email,
    required this.fullName,
    required this.role,
    this.reputationScore = 10,
    this.isVerified = true,
    this.isActive = true,
    this.createdAt,
  });

  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'] ?? '',
      email: json['email'] ?? '',
      fullName: json['full_name'] ?? json['fullName'] ?? 'Citizen',
      role: json['role'] ?? 'user',
      reputationScore: json['reputation_score'] ?? json['reputationScore'] ?? 10,
      isVerified: json['is_verified'] ?? json['isVerified'] ?? true,
      isActive: json['is_active'] ?? json['isActive'] ?? true,
      createdAt: json['created_at'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'full_name': fullName,
      'role': role,
      'reputation_score': reputationScore,
      'is_verified': isVerified,
      'is_active': isActive,
      'created_at': createdAt,
    };
  }
}
