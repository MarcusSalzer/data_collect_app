import 'package:data_app2/data/user_schema.dart';
import 'package:material_ui/material_ui.dart';

class EvtBlobSummaryIndicator extends StatelessWidget {
  final Iterable<UserBlobRec> _blobs;

  const EvtBlobSummaryIndicator(this._blobs, {super.key});
  @override
  Widget build(BuildContext context) {
    return Text(_blobs.map((b) => "*${b.schemaId}").join(", "));
  }
}
