import 'package:material_ui/material_ui.dart';

void simpleSnack(BuildContext context, String text, {Color? color}) {
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(
      content: Text(
        text,
        style: TextStyle(color: color),
      ),
    ),
  );
}
