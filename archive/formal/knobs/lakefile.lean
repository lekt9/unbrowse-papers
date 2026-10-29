import Lake
open Lake DSL

package knobs

lean_lib Knobs

@[default_target]
lean_exe knobsmc where
  root := `Main
  moreLeancArgs := #["-O3"]
