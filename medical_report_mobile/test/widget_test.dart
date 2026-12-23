
import 'package:flutter_test/flutter_test.dart';
import 'package:medical_report_mobile/main.dart';

void main() {
  testWidgets('MediSimplify AI home screen loads', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const MediSimplifyApp());

    expect(find.text('MediSimplify AI'), findsOneWidget);
    expect(find.text('Understand your health better.'), findsOneWidget);
    expect(find.text('Select Report'), findsOneWidget);
  });
}
