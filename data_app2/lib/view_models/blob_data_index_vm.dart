import 'package:data_app2/data/user_schema.dart';
import 'package:data_app2/repos/blob_repos.dart';
import 'package:material_ui/material_ui.dart';

class BlobIndexVm extends ChangeNotifier {
  final BlobRepo _repo;

  // data
  List<UserBlobRec>? items;
  BlobIndexVm(this._repo);

  Future<void> load() async {
    items = (await _repo.all()).toList();
    notifyListeners();
  }
}
