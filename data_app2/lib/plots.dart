import 'dart:math';
import 'package:fl_chart/fl_chart.dart';
import 'package:material_ui/material_ui.dart';

class EventPieChart extends StatelessWidget {
  const EventPieChart({
    super.key,
    required this.timings,
    required this.colors,
    this.nTitles = 6,
  });

  final List<MapEntry<String, Duration>> timings;
  final List<Color?> colors;

  final int nTitles;

  @override
  Widget build(BuildContext context) {
    return ConstrainedBox(
      constraints: BoxConstraints.loose(Size.fromWidth(320)),
      child: AspectRatio(
        aspectRatio: 1.0,
        child: PieChart(
          PieChartData(
            sections: [
              for (int i = 0; i < timings.length; i++)
                PieChartSectionData(
                  value: max(timings[i].value.inMinutes.toDouble(), 1),
                  radius: 100,
                  title: i < nTitles ? timings[i].key : "",
                  titleStyle: TextStyle(shadows: [Shadow(blurRadius: 3)]),
                  color: timings[i].key == "other" ? Colors.grey : colors[i % colors.length],
                ),
            ],
          ),
          duration: Duration(milliseconds: 200),
          curve: Curves.decelerate,
        ),
      ),
    );
  }
}

FlTitlesData minimalTitlesData(String xlabel, String ylabel) {
  return FlTitlesData(
    show: true,
    bottomTitles: AxisTitles(
      axisNameWidget: Text(xlabel),
      sideTitles: SideTitles(showTitles: true),
    ),
    leftTitles: AxisTitles(
      axisNameWidget: Text(ylabel),
      sideTitles: SideTitles(showTitles: false),
    ),
    topTitles: AxisTitles(
      sideTitles: SideTitles(showTitles: false),
    ),
    rightTitles: AxisTitles(
      sideTitles: SideTitles(showTitles: false),
    ),
  );
}
