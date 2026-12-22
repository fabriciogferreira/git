import os
import unittest

from pre_qa.plan import (
    EVIDENCE_FILENAME,
    NOTEBOOK_COMO_VALIDAR_PAGE_NAME,
    allow_force_with_lease,
    assignee_github_hints,
    audit_bodies_for,
    author_handoff_blocker,
    evidence_handoff_blocker,
    base_branch,
    commit_entry_for,
    commit_message_for,
    commit_message_problem,
    commit_paths_for,
    dirty_outside_allowlist,
    skipped_gates_from_payload,
    tests_gate_blocks,
    find_notebook_page_id,
    funnel_form_targets,
    handoff_kind,
    parse_notebook_como_validar,
    pick_stage,
    porcelain_secrets,
    pr_approve_outcome,
    pr_body,
    pr_decision,
    pr_field_updates,
    previous_author_evidence_gap,
    project_has_assignee,
    project_has_revisor,
    push_stderr_is_non_fast_forward,
    all_repos_for,
    is_private_test_repo,
    private_test_base,
    private_test_repo_candidates,
    private_test_repos_for,
    repos_for,
    resolve_repo_path,
    restriction_needs_assignee,
    restriction_needs_revisor,
    review_destination,
    reviewers_from_config,
    should_toggle_checklist,
    typecheck_blocks,
)


class PlanTest(unittest.TestCase):
    def test_pr_approve_outcome(self) -> None:
        self.assertEqual(pr_approve_outcome(0, ""), "approved")
        self.assertEqual(
            pr_approve_outcome(1, "Can not approve your own pull request"),
            "skipped",
        )
        self.assertEqual(
            pr_approve_outcome(1, "Pull request already approved by reviewer"),
            "skipped",
        )
        self.assertEqual(pr_approve_outcome(1, "HTTP 401"), "needs_work")

    def test_stage_prefers_the_active_handoff(self) -> None:
        self.assertEqual(pick_stage(["Backlog", "QA/CR"]), "QA/CR")
        self.assertEqual(pick_stage(["em progresso"]), "Em progresso")
        self.assertEqual(
            pick_stage(["em andamento"], project="televisao"), "Em andamento"
        )
        self.assertEqual(handoff_kind("Corrigir"), "author")
        self.assertEqual(handoff_kind("Em andamento"), "author")
        self.assertEqual(handoff_kind("QA/CR"), "colleague")
        self.assertEqual(handoff_kind("Revisão produção"), "production")
        self.assertEqual(handoff_kind("Revisão de produção"), "production")
        self.assertEqual(handoff_kind("Concluído"), "stop")

    def test_review_destination(self) -> None:
        self.assertEqual(review_destination("QA/CR", "pass"), "Validação")
        self.assertEqual(review_destination("QA/CR", "fail"), "Corrigir")
        self.assertIsNone(review_destination("QA/CR", "reviewer-fix"))
        self.assertEqual(review_destination("Revisão produção", "pass"), "Concluído")
        self.assertEqual(review_destination("Revisão produção", "Fail"), "Corrigir")
        self.assertIsNone(review_destination("Revisão produção", "blocked"))

    def test_typecheck_gate(self) -> None:
        self.assertIsNone(typecheck_blocks("pass"))
        self.assertIsNone(typecheck_blocks("empty"))
        self.assertIn("missing", typecheck_blocks("missing") or "")
        self.assertIn("needs_work", typecheck_blocks("needs_work") or "")

    def test_tests_gate_honors_user_skip(self) -> None:
        self.assertIn("needs_work", tests_gate_blocks("needs_work") or "")
        self.assertIsNone(tests_gate_blocks("needs_work", skipped={"tests"}))
        self.assertIsNone(tests_gate_blocks("pass"))
        self.assertEqual(
            skipped_gates_from_payload({"version": 1, "skipped": ["tests", "Tests"]}),
            {"tests"},
        )

    def test_author_handoff_blocks_without_evidence(self) -> None:
        self.assertIn(EVIDENCE_FILENAME, author_handoff_blocker(evidence=None) or "")
        self.assertIn(EVIDENCE_FILENAME, author_handoff_blocker(evidence="  ") or "")
        self.assertIsNone(author_handoff_blocker(evidence="### Evidência — 1º Correção\n"))
        self.assertEqual(
            author_handoff_blocker(evidence=None),
            evidence_handoff_blocker(evidence=None),
        )
        self.assertFalse(previous_author_evidence_gap(None))
        self.assertFalse(previous_author_evidence_gap({"status": "pass", "handoff": "author"}))
        self.assertTrue(
            previous_author_evidence_gap(
                {
                    "status": "needs_work",
                    "handoff": "author",
                    "media": {"evidence": {"status": "needs_work"}},
                }
            )
        )

    def test_pr_decision_reuses_open_and_creates_after_merge(self) -> None:
        open_pr = [{"state": "OPEN", "number": 2}, {"state": "MERGED", "number": 1}]
        self.assertEqual(pr_decision("Corrigir", open_pr), "reuse")
        self.assertEqual(pr_decision("Corrigir", [{"state": "MERGED"}]), "create")
        self.assertEqual(pr_decision("Em progresso", []), "create")
        self.assertEqual(pr_decision("Em progresso", [{"state": "OPEN"}]), "reuse")
        self.assertEqual(pr_decision("Em andamento", []), "create")
        self.assertEqual(pr_decision("Em andamento", [{"state": "OPEN"}]), "reuse")

    def test_checklist_only_for_new_olie_pr(self) -> None:
        self.assertTrue(should_toggle_checklist("olie", True))
        self.assertFalse(should_toggle_checklist("olie", False))
        self.assertFalse(should_toggle_checklist("locav", True))

    def test_commit_message_must_be_conventional(self) -> None:
        payload = {"repos": {"api-main": "feat(funnel): count usage once\n\nWhy."}}
        message = commit_message_for(payload, "api-main")
        self.assertIsNone(commit_message_problem(message, "api-main"))
        self.assertIsNone(commit_message_for(payload, "olie-fronts"))
        self.assertIsNone(commit_paths_for(payload, "api-main"))
        self.assertIn("missing", commit_message_problem(None) or "")
        self.assertIn("conventional", commit_message_problem("updated stuff") or "")

    def test_commit_entry_allowlist_object(self) -> None:
        payload = {
            "repos": {
                "api-main": {
                    "message": "test(automation): cover edges\n\nWhy.",
                    "paths": [
                        "tests/Feature/A.php",
                        "./tests/Feature/A.php",
                        "tests/Unit/B.php",
                    ],
                }
            }
        }
        message, paths, err = commit_entry_for(payload, "api-main")
        self.assertIsNone(err)
        self.assertEqual(message, "test(automation): cover edges\n\nWhy.")
        self.assertEqual(
            paths,
            ["tests/Feature/A.php", "tests/Unit/B.php"],
        )
        self.assertEqual(commit_paths_for(payload, "api-main"), paths)
        self.assertEqual(
            dirty_outside_allowlist(
                {"tests/Feature/A.php", "tests/Unit/B.php", "fixture.json"},
                paths or [],
            ),
            ["fixture.json"],
        )
        bad = {"repos": {"api-main": {"message": "feat(x): y", "paths": []}}}
        _m, _p, bad_err = commit_entry_for(bad, "api-main")
        self.assertIn("non-empty", bad_err or "")

    def test_api_main_scope_rejects_hyphen(self) -> None:
        bad = "feat(project-funnel): nested template projects\n\nWhy."
        problem = commit_message_problem(bad, "api-main")
        self.assertIsNotNone(problem)
        self.assertIn("scopeCase", problem or "")
        self.assertIsNone(commit_message_problem(bad, "olie-fronts"))
        self.assertIsNone(
            commit_message_problem("feat(funnels): nested template projects\n\nWhy.", "api-main")
        )

    def test_pr_body_required_for_locav_and_optional_for_olie(self) -> None:
        payload = {"repos": {"LocavApi": "## O que mudou\nok"}}
        body, err = pr_body("locav", payload, "LocavApi")
        self.assertEqual(body, "## O que mudou\nok")
        self.assertIsNone(err)
        missing, missing_err = pr_body("locav", payload, "locav-front")
        self.assertIsNone(missing)
        self.assertIn("locav-front", missing_err or "")
        olie_body, olie_err = pr_body("olie", None, "api-main")
        self.assertIsNone(olie_body)
        self.assertIsNone(olie_err)

    def test_secrets_and_pr_fields(self) -> None:
        self.assertEqual(
            porcelain_secrets('?? .env\n M .env.example\n?? "app/credentials.json"\n'),
            [".env", "app/credentials.json"],
        )
        self.assertEqual(
            porcelain_secrets("M  .env.testing\n M .env.testing\n?? .env.testing\n M .env.local\n"),
            [".env.testing", ".env.local"],
        )
        updates = pr_field_updates(
            "locav",
            [
                {"id": 1, "label": "Pull Request (front)", "answer": "[]"},
                {"id": 2, "label": "Pull Request (back)", "answer": None},
            ],
            [{"repo": "LocavApi", "url": "https://github.com/org/LocavApi/pull/9"}],
        )
        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0]["id"], 2)
        self.assertIn("pull/9", updates[0]["answer"])

    def test_funnel_form_targets_prefers_funnel_over_steps_only(self) -> None:
        targets = funnel_form_targets(
            {
                "forms": {
                    "forms_from_project_funnel": [
                        {"form_id": 117, "project_funnel_id": 728},
                    ],
                    "forms_from_project_funnel_steps": [],
                }
            }
        )
        self.assertEqual(len(targets), 1)
        self.assertEqual(targets[0]["form_id"], 117)
        self.assertEqual(funnel_form_targets(None), [])
        self.assertEqual(
            audit_bodies_for({"repos": {"televisao-api": "  hello  ", "x": 1}}),
            {"televisao-api": "hello"},
        )

    def test_repo_map(self) -> None:
        self.assertIn("api-main", repos_for("olie"))
        self.assertEqual(base_branch("televisao"), "preview")
        self.assertEqual(repos_for("unknown"), ())
        self.assertEqual(private_test_repos_for("olie"), ("olie-front-tests",))
        self.assertEqual(private_test_repos_for("locav"), ())
        self.assertEqual(
            private_test_repos_for("televisao"),
            ("televisao-front-e2e", "televisao-meet-front-e2e"),
        )
        self.assertTrue(is_private_test_repo("olie-front-tests"))
        self.assertTrue(is_private_test_repo("televisao-front-e2e"))
        self.assertFalse(is_private_test_repo("api-main"))
        self.assertEqual(private_test_base("olie-front-tests"), "main")
        self.assertEqual(private_test_base("televisao-front-e2e"), "main")
        self.assertIn("olie-front-tests", all_repos_for("olie"))
        self.assertNotIn("olie-front-tests", repos_for("olie"))
        self.assertIn("televisao-front-e2e", all_repos_for("televisao"))
        self.assertNotIn("televisao-front-e2e", repos_for("televisao"))

    def test_private_test_repo_path_candidates(self) -> None:
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as tmp:
            wt = Path(tmp)
            nested = wt / "git" / "olie" / "olie-front-tests"
            nested.mkdir(parents=True)
            (nested / ".git").mkdir()
            cands = private_test_repo_candidates(wt, "olie-front-tests")
            self.assertIn(nested, cands)
            self.assertEqual(resolve_repo_path(wt, "olie-front-tests", private=True), nested)
            self.assertIsNone(resolve_repo_path(wt, "api-main"))
            tv = wt / "git" / "televisao" / "televisao-front-e2e"
            tv.mkdir(parents=True)
            (tv / ".git").mkdir()
            self.assertEqual(
                resolve_repo_path(wt, "televisao-front-e2e", private=True),
                tv,
            )

    def test_project_has_assignee(self) -> None:
        self.assertFalse(project_has_assignee({"users": [{"pivot": {"role": "creator"}}]}))
        self.assertTrue(
            project_has_assignee({"users": [{"pivot": {"role": "assignee"}}, {"pivot": {"role": "creator"}}]})
        )
        self.assertFalse(project_has_assignee({}))

    def test_ensure_board_assignee_assigns_me_when_empty(self) -> None:
        from unittest import mock

        from pre_qa.mgmt import ensure_board_assignee

        project = {"users": [{"pivot": {"role": "creator"}}]}
        with (
            mock.patch("pre_qa.mgmt.me_user", return_value={"id": "u-1", "name": "Eu"}),
            mock.patch("pre_qa.mgmt.add_project_assignee") as add,
        ):
            out = ensure_board_assignee("tok", project, "DOP-1", dry_run=False)
        self.assertEqual(out["status"], "assigned")
        self.assertEqual(out["name"], "Eu")
        add.assert_called_once_with("tok", "DOP-1", "u-1")

    def test_ensure_board_assignee_skips_when_present(self) -> None:
        from pre_qa.mgmt import ensure_board_assignee

        project = {"users": [{"pivot": {"role": "assignee"}}]}
        out = ensure_board_assignee("tok", project, "DOP-1", dry_run=False)
        self.assertEqual(out, {"status": "ok", "action": "already"})

    def test_restriction_needs_assignee(self) -> None:
        self.assertTrue(
            restriction_needs_assignee(
                'outgoing_restrictions ... "id":8663,"name":"Para sair da etapa \\"em progresso\\" é preciso ter um usuário atribuído"'
            )
        )
        self.assertTrue(restriction_needs_assignee('{"field":"assignee","operator":"is_not_null"}'))
        self.assertFalse(restriction_needs_assignee("incoming_restrictions docs form"))

    def test_project_has_revisor(self) -> None:
        empty = {
            "all_forms_answers": [
                {"answers": [{"id": 1463, "answer": None}]},
            ]
        }
        filled = {
            "all_forms_answers": [
                {
                    "answers": [
                        {
                            "id": 1463,
                            "answer": '[{"id":"u-1","name":"Eu"}]',
                        }
                    ]
                }
            ]
        }
        self.assertFalse(project_has_revisor(empty))
        self.assertTrue(project_has_revisor(filled))
        self.assertFalse(project_has_revisor({}))

    def test_project_user_is_assignee_and_revisor(self) -> None:
        from pre_qa.plan import project_user_is_assignee, project_user_is_revisor

        project = {
            "users": [
                {"id": "a-1", "pivot": {"role": "assignee"}},
                {"id": "c-1", "pivot": {"role": "creator"}},
            ],
            "all_forms_answers": [
                {
                    "answers": [
                        {
                            "id": 2068,
                            "answer": '[{"id":"r-1","name":"Rev"},{"id":"r-2","name":"Outro"}]',
                        }
                    ]
                }
            ],
        }
        self.assertTrue(project_user_is_assignee(project, "a-1"))
        self.assertFalse(project_user_is_assignee(project, "c-1"))
        self.assertFalse(project_user_is_assignee(project, "r-1"))
        self.assertTrue(project_user_is_revisor(project, "r-1", field_id=2068))
        self.assertTrue(project_user_is_revisor(project, "r-2", field_id=2068))
        self.assertFalse(project_user_is_revisor(project, "a-1", field_id=2068))

    def test_restriction_needs_revisor(self) -> None:
        self.assertTrue(
            restriction_needs_revisor(
                'outgoing_restrictions ... "id":8665,"name":"Atribuir o revisor"'
            )
        )
        self.assertTrue(restriction_needs_revisor("incoming_restrictions Atribuir revisor 8664"))
        self.assertFalse(restriction_needs_revisor("outgoing_restrictions 8663 assignee"))

    def test_ensure_board_revisor_sets_authenticated_user(self) -> None:
        from unittest import mock

        from pre_qa.mgmt import ensure_board_revisor

        project = {"all_forms_answers": [{"answers": [{"id": 1463, "answer": None}]}]}
        forms = {
            "forms": {
                "forms_from_project_funnel": [
                    {
                        "pivot_class": "App\\Models\\ProjectFunnelAssignment",
                        "form_id": 254,
                        "project_id": "p-1",
                        "project_funnel_id": 286,
                        "father_class": "App\\Models\\Project",
                        "father_id": "p-1",
                    }
                ]
            }
        }
        with (
            mock.patch("pre_qa.mgmt.me_user", return_value={"id": "u-1", "name": "Eu"}),
            mock.patch("pre_qa.mgmt.mcp_call", side_effect=[forms, {"message": "ok"}]) as call,
        ):
            out = ensure_board_revisor("tok", project, "p-1", dry_run=False)
        self.assertEqual(out["status"], "set")
        self.assertEqual(out["user_id"], "u-1")
        self.assertEqual(call.call_args_list[1].args[1], "set-form-answers-tool")

    def test_ensure_board_revisor_skips_when_present(self) -> None:
        from pre_qa.mgmt import ensure_board_revisor

        project = {
            "all_forms_answers": [
                {"answers": [{"id": 1463, "answer": '[{"id":"u-9","name":"Já"}]'}]}
            ]
        }
        out = ensure_board_revisor("tok", project, "p-1", dry_run=False)
        self.assertEqual(out, {"status": "ok", "action": "already"})

    def test_add_authenticated_revisor_appends_when_not_assignee(self) -> None:
        import json
        from unittest import mock

        from pre_qa.mgmt import add_authenticated_revisor

        project = {
            "users": [{"id": "author", "pivot": {"role": "assignee"}}],
            "all_forms_answers": [
                {
                    "answers": [
                        {"id": 2068, "answer": '[{"id":"r-1","name":"Já"}]'}
                    ]
                }
            ],
        }
        forms = {
            "forms": {
                "forms_from_project_funnel": [
                    {
                        "form_id": 117,
                        "project_id": "p-1",
                        "project_funnel_id": 333,
                    }
                ]
            }
        }
        with (
            mock.patch(
                "pre_qa.mgmt.me_user",
                return_value={"id": "me-1", "name": "Eu"},
            ),
            mock.patch(
                "pre_qa.mgmt.mcp_call", side_effect=[forms, {"message": "ok"}]
            ) as call,
        ):
            out = add_authenticated_revisor(
                "tok",
                project,
                "p-1",
                form_id=117,
                field_id=2068,
                dry_run=False,
            )
        self.assertEqual(out["status"], "added")
        payload = call.call_args_list[1].args[2]
        answer = json.loads(payload["form_answers"][0]["answer"])
        self.assertEqual(
            answer,
            [{"id": "r-1", "name": "Já"}, {"id": "me-1", "name": "Eu"}],
        )

    def test_add_authenticated_revisor_skips_assignee_and_already(self) -> None:
        from unittest import mock

        from pre_qa.mgmt import add_authenticated_revisor

        as_assignee = {
            "users": [{"id": "me-1", "pivot": {"role": "assignee"}}],
            "all_forms_answers": [{"answers": [{"id": 2068, "answer": None}]}],
        }
        already = {
            "users": [{"id": "author", "pivot": {"role": "assignee"}}],
            "all_forms_answers": [
                {
                    "answers": [
                        {"id": 2068, "answer": '[{"id":"me-1","name":"Eu"}]'}
                    ]
                }
            ],
        }
        with mock.patch(
            "pre_qa.mgmt.me_user", return_value={"id": "me-1", "name": "Eu"}
        ):
            self.assertEqual(
                add_authenticated_revisor(
                    "tok",
                    as_assignee,
                    "p-1",
                    form_id=117,
                    field_id=2068,
                    dry_run=False,
                )["action"],
                "assignee_skip",
            )
            self.assertEqual(
                add_authenticated_revisor(
                    "tok",
                    already,
                    "p-1",
                    form_id=117,
                    field_id=2068,
                    dry_run=False,
                )["action"],
                "already",
            )

    def test_assignee_defaults_to_me(self) -> None:
        os.environ.pop("WORKVM_PR_ASSIGNEE", None)
        self.assertEqual(assignee_github_hints({}, defaults={}, login_map={}), ["@me"])
        self.assertEqual(
            assignee_github_hints(
                {"users": [{"name": "Fabricio Ferreira", "email": "a@b.c"}]},
                defaults={},
                login_map={"Fabricio Ferreira": "fabriciogferreira"},
            ),
            ["fabriciogferreira"],
        )
        self.assertEqual(
            assignee_github_hints({}, defaults={"assignees": ["someone"]}, login_map={}),
            ["someone"],
        )

    def test_reviewers_from_defaults_exclude_assignees(self) -> None:
        os.environ.pop("WORKVM_PR_REVIEWERS", None)
        self.assertEqual(
            reviewers_from_config(
                ["@me", "fabriciogferreira"],
                defaults={"reviewers": ["viniciusrvcruz", "fabriciogferreira", "@me"]},
            ),
            ["viniciusrvcruz"],
        )
        self.assertEqual(reviewers_from_config(["@me"], defaults={}), [])

    def test_push_nff_and_force_with_lease_guards(self) -> None:
        self.assertTrue(
            push_stderr_is_non_fast_forward(
                "! [rejected] feature/x -> feature/x (non-fast-forward)\n"
                "error: failed to push some refs\n"
                "hint: Updates were rejected because the tip of your current branch is behind\n"
                "hint: its remote counterpart. If you want to integrate the remote changes,\n"
                "hint: use 'git pull' before pushing again.\n"
                "hint: See the 'Note about fast-forwards' in 'git push --help' for details.\n"
            )
        )
        self.assertTrue(
            push_stderr_is_non_fast_forward(
                "error: failed to push some refs to 'origin'\nhint: Updates were rejected. hint: fetch first"
            )
        )
        self.assertFalse(push_stderr_is_non_fast_forward("Permission denied (publickey)."))
        self.assertTrue(allow_force_with_lease("feature/DOP-1140-funnel-config-unified-api"))
        self.assertFalse(allow_force_with_lease("develop"))
        self.assertFalse(allow_force_with_lease("preview"))
        self.assertFalse(allow_force_with_lease("main"))
        self.assertFalse(allow_force_with_lease(""))

    def test_parse_notebook_como_validar(self) -> None:
        raw = (
            '{"version":1,"name":"Como validar em produção",'
            '"markdown":"## Como validar\\n\\n1. Clique em Clientes."}'
        )
        parsed = parse_notebook_como_validar(raw)
        self.assertIsNotNone(parsed)
        assert parsed is not None
        self.assertEqual(parsed["name"], NOTEBOOK_COMO_VALIDAR_PAGE_NAME)
        self.assertIn("Clique em Clientes", parsed["markdown"])
        self.assertIsNone(parse_notebook_como_validar(None))
        self.assertIsNone(parse_notebook_como_validar("{}"))
        self.assertIsNone(
            parse_notebook_como_validar(
                '{"name":"Outra página","markdown":"x"}'
            )
        )

    def test_find_notebook_page_id(self) -> None:
        pages = [
            {
                "id": 1,
                "name": "Página principal",
                "children": [
                    {"id": 2, "name": NOTEBOOK_COMO_VALIDAR_PAGE_NAME, "children": []},
                ],
            }
        ]
        self.assertEqual(find_notebook_page_id(pages, NOTEBOOK_COMO_VALIDAR_PAGE_NAME), 2)
        self.assertIsNone(find_notebook_page_id(pages, "Ausente"))


if __name__ == "__main__":
    unittest.main()
