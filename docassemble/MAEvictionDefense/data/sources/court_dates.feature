# Leave optional checkboxes at their interview defaults unless a scenario changes them.
# ALKiln v5 reads aria-checked on labels; current native checkbox labels omit it,
# so repeating an existing default in a story table can toggle the wrong answer.

Feature: MADE tests

Since the tests are so long and many scenarios don't conflict, some have been combined.

- [√] User has a court date scheduled (Expected: Should get a court date printed on the Answer.)
- [√] User does not have a court date scheduled (Expected: Court date should be printed as "TBD" on the Answer.)
- [√] User court date has already passed. (Expected: Should get an exit warning screen. You can stop after the warning screen is reached.)
- [√] User has a "fault" case (something other than non-payment of rent) (Expected: No bugs along the way)
- [√] User has a public housing voucher. (Expected: No bugs along the way)
- [√] User has a delay in receiving RAFT rental assistance which caused to fall behind in rent. (Expected: Causes 2 paragraphs to appear in the answer: RAFT defense should appear on the answer. Relief requested should include a delay in the case until RAFT is completed.)
- Attorney worksheet: entering an appearance and ghostwriting, discovery review,
  paper signing, service, and downloads in a no-fault case.

# Leave initially unchecked checkboxes out of the tables. ALKiln v5 reads the
# label's aria-checked attribute, absent from newer docassemble native checkboxes,
# and can check an empty box when asked to set False. Keep explicit radio answers
# and False responses that turn off the prechecked reminder checkboxes.

@fast @1 

Scenario: User's court date has passed
  Given I start the interview at "eviction"
  And the max seconds for each step is 200
  Then I get to the question id "not right interview" with this data:
    | var | value | trigger |
    | person_answering | tenant |  |
    | how_to_answer | continue |  |
    | case.status | late |  |

@slow @4 @fault
Scenario: User has a "fault" case with NO court date
  Given I start the interview at "eviction"
  And the max seconds for each step is 200
  Then I get to the question id "case postponed" with this data:
    | var | value | trigger |
    | person_answering | tenant |  |
    | how_to_answer | continue |  |
    | case.status | summons |  |
    | tenant.address.address | 112 Southampton St. |  |
    | tenant.address.unit | 1 |  |
    | tenant.address.city | Boston |  |
    | tenant.address.state | MA |  |
    | tenant.address.zip | 02118 |  |
    | facts.tenant_address_is_eviction_address | True |  |
    | tenant.name.first | Uli |  |
    | tenant.name.last | Ulther |  |
    | additional_tenants.there_are_any | False |  |
    | tenant.name_different_on_summons | False |  |
    | email_after_completion | False |  |
    | remind_user | False |  |
    | survey_user | False |  |
    | edit_contact_info | False |  |
    | landlord.name.text | Len Lessor |  |
    | landlord.organization_type | other |  |
    | court | macourts[31] |  |
    | transfer_to_housing_court | False |  |
    | landlord.has_attorney | False |  |
    | case.entry_date | today - 10 |  |
    | case.hearing_date_assigned | False |  |
  Then I should see the phrase "Your first court-event date is not known yet"
  And I tap the "#daquestion button[type='submit'][value='0']" element
  Then I get to the question id "signature" with this data:
    | var | value | trigger |
    | eviction_all_reasons['fault'] | True |  |
    | fault_basis['overcrowding'] | True |  |
    | fault.did_not_occur | True |  |
    | fault.not_violation_of_agreement | True |  |
    | initial_defense.avoidance_of_forfeiture | True |  |
    | facts.tenant_movein | today - 730 |  |
    | facts.tenant_rent_share | 1 |  |
    | facts.tenant_rent_frequency | week |  |
    | tenancy_type | lease |  |
    | notice_type | thirty_day |  |
    | ntq_includes_tenant_name | True |  |
    | ntq_includes_all_tenants | True |  |
    | ntq_includes_correct_address | True |  |
    | lease_type | fixed_term |  |
    | lease_end_date | today + 365 |  |
    | date_received_ntq | today - 90 |  |
    | date_received_summons | today - 20 |  |
    | summons_in_hand | True |  |
    | ntq_matches_summons | True |  |
    | summons_includes_all_tenants | True |  |
    | summons_includes_correct_address | True |  |
    | post_ntq_waiver['None'] | True |  |
    | show_defense_summary | continue |  |
    | retaliation.is_retaliated | False |  |
    | tenant.is_discriminated | False |  |
    | claim_jurytrial | False |  |
    | needs_time_because | Busy |  |
    | tenant_review_discovery | False |  |
  And I set the var "signature_choice" to "this device"
  And I sign
  And I tap to continue
  Then I get to the question id "download screen" with this data:
    | var | value | trigger |
    | method_of_service | emailed |  |
    | service_date | today |  |
    | ask_intake_questions | skip |  |
  And I wait 1 second
  Then I download "Eviction_Forms.zip"

@slow @5 @publichousing
Scenario: User has a public housing voucher with a court date
  Given I start the interview at "eviction"
  And the max seconds for each step is 200
  Then I get to the question id "signature" with this data:
    | var | value | trigger |
    | person_answering | tenant |  |
    | how_to_answer | continue |  |
    | case.status | summons |  |
    | tenant.address.address | 112 Southampton St. |  |
    | tenant.address.unit | 1 |  |
    | tenant.address.city | Boston |  |
    | tenant.address.state | MA |  |
    | tenant.address.zip | 02118 |  |
    | facts.tenant_address_is_eviction_address | True |  |
    | tenant.name.first | Uli |  |
    | tenant.name.last | Ulther |  |
    | additional_tenants.there_are_any | False |  |
    | tenant.name_different_on_summons | False |  |
    | email_after_completion | False |  |
    | remind_user | False |  |
    | survey_user | False |  |
    | edit_contact_info | False |  |
    | landlord.name.text | Len Lessor |  |
    | landlord.organization_type | other |  |
    | court | macourts[31] |  |
    | transfer_to_housing_court | False |  |
    | landlord.has_attorney | False |  |
    | case.entry_date | today - 10 |  |
    | case.hearing_date_assigned | True |  |
    | case.first_event | today + 60 |  |
    | eviction_all_reasons['nonpayment'] | True |  |
    | tenant_got_accompanying_form | False |  |
    | facts.tenant_has_subsidy | True |  |
    | subsidy_type | Section 8 voucher |  |
    | delay_in_raft | False |  |
    | facts.tenant_movein | today - 730 |  |
    | facts.tenant_rent_share | 1 |  |
    | facts.tenant_contract_rent | 100 |  |
    | facts.tenant_rent_frequency | week |  |
    | tenancy_type | lease |  |
    | notice_type | fourteen_day |  |
    | ntq_includes_tenant_name | True |  |
    | ntq_includes_all_tenants | True |  |
    | ntq_includes_correct_address | True |  |
    | behind_in_rent | True |  |
    | initial_defense.avoidance_of_forfeiture | True |  |
    | paid_rent_owed | True |  |
    | cure_date | today - 15 |  |
    | lease_type | self_extending |  |
    | date_received_ntq | today - 90 |  |
    | date_received_summons | today - 20 |  |
    | summons_in_hand | True |  |
    | ntq_matches_summons | True |  |
    | summons_includes_all_tenants | True |  |
    | summons_includes_correct_address | True |  |
    | post_ntq_waiver['None'] | True |  |
    | subsidized_housing.pha_pays_rent | True |  |
    | show_defense_summary | continue |  |
    | subsidized_housing.no_proper_termination | True |  |
    | subsidized_housing.no_just_cause | True |  |
    | subsidized_housing.no_ntq_to_agency | False |  |
    | subsidized_housing.vawa | False |  |
    | bad_conditions.conditions['None'] | True |  |
    | retaliation.is_retaliated | False |  |
    | tenant.is_discriminated | False |  |
    | claim_jurytrial | False |  |
    | needs_time_because | Busy |  |
    | tenant_review_discovery | False |  |
  And I set the var "signature_choice" to "this device"
  And I sign
  And I tap to continue
  Then I get to the question id "download screen" with this data:
    | var | value | trigger |
    | method_of_service | emailed |  |
    | service_date | today |  |
    | ask_intake_questions | skip |  |
  And I wait 1 second
  Then I download "Eviction_Forms.zip"

@slow @6 @raft
Scenario: User fell behind because of RAFT delay
  Given I start the interview at "eviction"
  And the max seconds for each step is 200
  Then I get to the question id "signature" with this data:
    | var | value | trigger |
    | person_answering | tenant |  |
    | how_to_answer | continue |  |
    | case.status | summons |  |
    | tenant.address.address | 112 Southampton St. |  |
    | tenant.address.unit | 1 |  |
    | tenant.address.city | Boston |  |
    | tenant.address.state | MA |  |
    | tenant.address.zip | 02118 |  |
    | facts.tenant_address_is_eviction_address | True |  |
    | tenant.name.first | Uli |  |
    | tenant.name.last | Ulther |  |
    | additional_tenants.there_are_any | False |  |
    | tenant.name_different_on_summons | False |  |
    | email_after_completion | False |  |
    | remind_user | False |  |
    | survey_user | False |  |
    | edit_contact_info | False |  |
    | landlord.name.text | Len Lessor |  |
    | landlord.organization_type | other |  |
    | court | macourts[31] |  |
    | transfer_to_housing_court | False |  |
    | landlord.has_attorney | False |  |
    | case.entry_date | today - 10 |  |
    | case.hearing_date_assigned | True |  |
    | case.first_event | today + 60 |  |
    | eviction_all_reasons['nonpayment'] | True |  |
    | tenant_got_accompanying_form | False |  |
    | delay_in_raft | True |  |
    | discrimination.raft_refusal | True |  |
    | facts.tenant_movein | today - 730 |  |
    | facts.tenant_has_subsidy | True |  |
    | subsidy_type | Section 8 voucher |  |
    | subsidized_housing.pha_pays_rent | True |  |
    | subsidized_housing.no_proper_termination | True |  |
    | subsidized_housing.no_just_cause | True |  |
    | subsidized_housing.no_ntq_to_agency | False |  |
    | subsidized_housing.vawa | False |  |
    | facts.tenant_rent_share | 1 |  |
    | facts.tenant_rent_frequency | month |  |
    | tenancy_type | lease |  |
    | notice_type | fourteen_day |  |
    | ntq_includes_tenant_name | True |  |
    | ntq_includes_all_tenants | True |  |
    | ntq_includes_correct_address | True |  |
    | behind_in_rent | True |  |
    | initial_defense.avoidance_of_forfeiture | True |  |
    | paid_rent_owed | True |  |
    | cure_date | today - 15 |  |
    | lease_type | fixed_term |  |
    | lease_end_date | today + 365 |  |
    | date_received_ntq | today - 90 |  |
    | date_received_summons | today - 20 |  |
    | summons_in_hand | True |  |
    | ntq_matches_summons | True |  |
    | summons_includes_all_tenants | True |  |
    | summons_includes_correct_address | True |  |
    | post_ntq_waiver['None'] | True |  |
    | show_defense_summary | continue |  |
    | bad_conditions.conditions['None'] | True |  |
    | retaliation.is_retaliated | False |  |
    | tenant.is_discriminated | True |  |
    | claim_jurytrial | False |  |
    | needs_time_because | Busy |  |
    | tenant_review_discovery | False |  |
  And I set the var "signature_choice" to "this device"
  And I sign
  And I tap to continue
  Then I get to the question id "download screen" with this data:
    | var | value | trigger |
    | method_of_service | emailed |  |
    | service_date | today |  |
    | ask_intake_questions | skip |  |
  And I wait 1 second
  Then I download "Eviction_Forms.zip"

@slow @attorney @worksheet
Scenario Outline: Attorney completes the no-fault worksheet with <representation> representation
  Given I start the interview at "eviction"
  And the max seconds for each step is 200
  Then I get to the question id "attorney worksheet" with this data:
    | var | value | trigger |
    | person_answering | attorney |  |
    | attorney_workflow | fast |  |
    | case.status | summons |  |
  # Stop at each discovery screen so this cannot silently use the tenant path.
  # Do not supply nonpayment/fault-only answers in this fresh no-fault session.
  Then I get to the question id "interrogatories" with this data:
    | var | value | trigger |
    | representation_type | <representation> |  |
    | tenants_attorney.name.first | Morgan |  |
    | tenants_attorney.name.last | Example |  |
    | tenants_attorney.bbo | 123456 |  |
    | tenants_attorney.phone_number | 202-555-0100 |  |
    | tenants_attorney.office | Example Legal Services |  |
    | tenants_attorney.address.address | 123 Example Street |  |
    | tenants_attorney.address.city | Boston |  |
    | tenants_attorney.address.state | MA |  |
    | tenants_attorney.address.zip | 02118 |  |
    | tenant.name.first | Taylor |  |
    | tenant.name.last | Example |  |
    | tenant.address.address | 112 Southampton St. |  |
    | tenant.address.unit | 1 |  |
    | tenant.address.city | Boston |  |
    | tenant.address.state | MA |  |
    | tenant.address.zip | 02118 |  |
    | facts.tenant_address_is_eviction_address | True |  |
    | additional_tenants.there_are_any | False |  |
    | tenant.name_different_on_summons | False |  |
    | email_after_completion | False |  |
    | remind_user | False |  |
    | survey_user | False |  |
    | landlord.name.text | Example Housing LLC |  |
    | landlord.organization_type | corporate |  |
    | landlord.address.address | 456 Example Street |  |
    | landlord.address.city | Boston |  |
    | landlord.address.state | MA |  |
    | landlord.address.zip | 02118 |  |
    | landlord.has_attorney | <plaintiff_has_counsel> |  |
    | landlords_attorney.name.text | Jordan Example |  |
    | landlords_attorney.address.address | 789 Example Street |  |
    | landlords_attorney.address.city | Boston |  |
    | landlords_attorney.address.state | MA |  |
    | landlords_attorney.address.zip | 02118 |  |
    | court | macourts[31] |  |
    | transfer_to_housing_court | False |  |
    | case.entry_date | today - 10 |  |
    | case.hearing_date_assigned | True |  |
    | case.first_event | today + 60 |  |
    | eviction_all_reasons['nofault'] | True |  |
    | nofault_basis['desire to sell'] | True |  |
    | facts.tenant_movein | today - 730 |  |
    | facts.tenant_rent_share | 1500 |  |
    | facts.tenant_rent_frequency | month |  |
    | tenancy_type | taw |  |
    | notice_type | thirty_day |  |
    | ntq_includes_tenant_name | True |  |
    | ntq_includes_all_tenants | True |  |
    | ntq_includes_correct_address | True |  |
    | date_received_ntq | today - 90 |  |
    | date_received_summons | today - 20 |  |
    | summons_in_hand | True |  |
    | ntq_matches_summons | True |  |
    | summons_includes_all_tenants | True |  |
    | summons_includes_correct_address | True |  |
    | post_ntq_waiver['None'] | True |  |
    | bad_conditions.conditions['None'] | True |  |
    | retaliation.is_retaliated | False |  |
    | tenant.is_discriminated | False |  |
    | initial_defense.custom_reason_for_dismissal | TEST ONLY - custom dismissal ground. |  |
    | initial_defense.custom_other | TEST ONLY - custom defense check. |  |
    | needs_time_because | TEST ONLY - additional time to move requested. |  |
    | claim_jurytrial | True |  |
  When I tap to continue
  Then the question id should be "document requests"
  When I tap to continue
  Then the question id should be "signature"
  When I set the var "signature_choice" to "paper"
  Then I get to the question id "download screen" with this data:
    | var | value | trigger |
    | service_recipient | <recipient> |  |
    | service_performed_by | <delivered_by> |  |
    | method_of_service | delivered in-hand |  |
    | service_date | today |  |
    | ask_intake_questions | skip |  |
  And I wait 1 second
  Then I download "Eviction_Forms.zip"

  Examples:
    | representation | plaintiff_has_counsel | recipient | delivered_by |
    | entering_appearance | True | attorney | advocate |
    | ghostwriting | False | landlord | tenant |
